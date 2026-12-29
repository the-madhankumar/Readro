import io
import os
import time
import urllib.request
import zipfile
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from pypdf import PdfReader, PdfWriter
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

from ..pipeline.enrich import run_pipeline

load_dotenv()

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
TERMINAL = {"completed", "partially_completed", "failed", "rejected"}

enrich_router = APIRouter()
client = SarvamAI(api_subscription_key=SARVAM_API_KEY)


class PdfPageRequest(BaseModel):
    pdf_path: str
    page_no: int
    language: str = "en-IN"


def extract_page_bytes(pdf_path: str, page_no: int) -> bytes:
    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)

    if not 1 <= page_no <= total_pages:
        raise ValueError(f"page_no {page_no} out of range (1..{total_pages})")

    writer = PdfWriter()
    writer.add_page(reader.pages[page_no - 1])

    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def parse_pdf_page_to_markdown(
    pdf_path: str,
    page_no: int,
    language: str = "en-IN",
    poll_interval: float = 5.0,
    timeout_seconds: float = 300.0,
) -> str:
    page_bytes = extract_page_bytes(pdf_path, page_no)

    job = client.doc_ai.parse(
        file=[(f"page_{page_no}.pdf", io.BytesIO(page_bytes), "application/pdf")],
        language=language,
        output_format="md",
    )

    deadline = time.monotonic() + timeout_seconds
    while True:
        status = client.doc_ai.get_status(job_id=job.job_id)
        if status.status in TERMINAL:
            break
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Sarvam Doc AI job {job.job_id} timed out")
        time.sleep(poll_interval)

    if status.status not in ("completed", "partially_completed"):
        raise RuntimeError(f"Sarvam Doc AI job {job.job_id} ended with status: {status.status}")

    download = client.doc_ai.get_download_url(job_id=job.job_id)
    with urllib.request.urlopen(download.url, timeout=60) as resp:
        zip_bytes = resp.read()

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        md_names = sorted(name for name in zf.namelist() if name.endswith(".md"))
        markdown_text = "\n\n".join(
            zf.read(name).decode("utf-8") for name in md_names
        ).strip()

    if not markdown_text:
        raise RuntimeError(f"No Markdown content returned for job {job.job_id}")

    return markdown_text


@enrich_router.post("/pages/prefetch")
def enrich_passage(request: PdfPageRequest):
    if not SARVAM_API_KEY:
        raise HTTPException(status_code=500, detail="SARVAM_API_KEY is not configured")

    try:
        markdown_text = parse_pdf_page_to_markdown(
            pdf_path=request.pdf_path,
            page_no=request.page_no,
            language=request.language,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except TimeoutError as exc:
        raise HTTPException(status_code=504, detail=str(exc)) from exc
    except ApiError as exc:
        status_code = exc.status_code if isinstance(exc.status_code, int) else 502
        raise HTTPException(status_code=status_code, detail=exc.body) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    result = run_pipeline(markdown_text)

    if result["status"] == "failed":
        raise HTTPException(
            status_code=result["code"],
            detail=result["message"],
        )

    return result