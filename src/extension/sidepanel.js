const CONFIG = {
    apiBaseUrl: "http://127.0.0.1:8000",

    endpoints: {
        prefetch: "/pages/prefetch",
        vocabulary: "/vocab/ask",
        concept: "/concept/concept",

        // Keep this path if it is your existing backend GET route.
        glossary: "/glossary/glossry",

        // DELETE /glossary/word/{word} (with query/body fallback)
        deleteGlossaryWord: "/glossary/word",
    },

    storageKeys: [
        "pdfPath",
        "pageNum",
        "language",
        "glossaryCache",
    ],

    defaultLanguage: "en-IN",
};

const LANGUAGE_NAMES = {
    hi: "Hindi",
    ta: "Tamil",
    te: "Telugu",
    kn: "Kannada",
    ml: "Malayalam",
    bn: "Bengali",
    mr: "Marathi",
    gu: "Gujarati",
};

// -----------------------------------------------------------------------------
// DOM ELEMENTS (populated on DOMContentLoaded so refs are never stale null)
// -----------------------------------------------------------------------------

const elements = {
    pdfPath: null,
    pageNum: null,
    languageSelect: null,
    uploadButton: null,
    wordInput: null,
    vocabularyButton: null,
    questionInput: null,
    conceptButton: null,
    output: null,
    status: null,
    responseCard: null,
    glossaryList: null,
    glossaryCount: null,
    glossaryToolbarCount: null,
    tabs: {
        vocabulary: null,
        concept: null,
        glossary: null,
    },
    panels: {
        vocabulary: null,
        concept: null,
        glossary: null,
    },
};

let glossaryCache = [];
let listenersBound = false;

function hydrateElements() {
    elements.pdfPath = document.getElementById("pdfPath");
    elements.pageNum = document.getElementById("pageNum");
    elements.languageSelect = document.getElementById("languageSelect");
    elements.uploadButton = document.getElementById("uploadBtn");
    elements.wordInput = document.getElementById("wordInput");
    elements.vocabularyButton = document.getElementById("askVocab");
    elements.questionInput = document.getElementById("questionInput");
    elements.conceptButton = document.getElementById("askConcept");
    elements.output = document.getElementById("out");
    elements.status = document.getElementById("statusLabel");
    elements.responseCard = document.getElementById("responseCard");
    elements.glossaryList = document.getElementById("glossaryList");
    elements.glossaryCount = document.getElementById("glossaryCount");
    elements.glossaryToolbarCount = document.getElementById("glossaryToolbarCount");

    elements.tabs = {
        vocabulary: document.getElementById("tabVocab"),
        concept: document.getElementById("tabConcept"),
        glossary: document.getElementById("tabGlossary"),
    };

    elements.panels = {
        vocabulary: document.getElementById("panelVocab"),
        concept: document.getElementById("panelConcept"),
        glossary: document.getElementById("panelGlossary"),
    };
}

// -----------------------------------------------------------------------------
// DOM HELPERS
// -----------------------------------------------------------------------------

function createElement(tagName, className = "", text = "") {
    const element = document.createElement(tagName);
    if (className) element.className = className;
    if (text !== undefined && text !== null) element.textContent = String(text);
    return element;
}

function renderSection(label, content) {
    const section = createElement("section", "result-section");
    section.append(
        createElement("h3", "result-section__title", label),
        createElement("p", "result-section__content", content)
    );
    return section;
}

function renderListSection(label, items = []) {
    const section = createElement("section", "result-section");
    section.appendChild(createElement("h3", "result-section__title", label));
    const list = createElement("ul", "detail-list");
    items.forEach((item) => list.appendChild(createElement("li", "", item)));
    section.appendChild(list);
    return section;
}

function showOutput(message, type = "info") {
    if (!elements.output) return;
    const className = type === "error" ? "message message--error" : "message";
    elements.output.replaceChildren(createElement("div", className, message));
}

function setStatus(label, state = "idle") {
    if (!elements.status) return;
    elements.status.textContent = label;
    elements.status.dataset.state = state;
}

function setButtonLoading(button, isLoading, loadingText = "Working...") {
    if (!button) return;

    if (isLoading) {
        if (!button.disabled) {
            button.dataset.previousLabel = button.textContent;
        }
        button.disabled = true;
        button.textContent = loadingText;
        return;
    }

    button.disabled = false;
    if (button.dataset.previousLabel) {
        button.textContent = button.dataset.previousLabel;
        delete button.dataset.previousLabel;
    }
}

function getCurrentPage() {
    const page = Number(elements.pageNum?.value);
    return Number.isFinite(page) && page >= 1 ? Math.floor(page) : 1;
}

function getSelectedLanguage() {
    return elements.languageSelect?.value || CONFIG.defaultLanguage;
}

function normalizeWordKey(word) {
    return String(word || "").trim().toLowerCase();
}

function parseJsonFenceFromContent(content) {
    if (typeof content !== "string") return null;
    const match = content.match(/```json\s*([\s\S]*?)```/i);
    if (!match) return null;
    try {
        return JSON.parse(match[1]);
    } catch {
        return null;
    }
}

// -----------------------------------------------------------------------------
// PDF CONTEXT
// -----------------------------------------------------------------------------

async function getPdfPathFromActiveTab() {
    if (typeof chrome === "undefined" || !chrome.tabs?.query) {
        throw new Error("Chrome tabs API is unavailable.");
    }

    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab?.url) throw new Error("No active browser tab found.");
    if (!tab.url.startsWith("file://")) throw new Error("Please open a local PDF file.");

    const url = new URL(tab.url);
    let path = decodeURIComponent(url.pathname);
    if (/^\/[a-zA-Z]:\//.test(path)) {
        path = path.slice(1);
    }
    return path;
}

async function resolvePdfContext({ syncInput = true } = {}) {
    const page_no = getCurrentPage();
    const language = getSelectedLanguage();
    let pdf_path = "";

    try {
        pdf_path = await getPdfPathFromActiveTab();
        if (syncInput && elements.pdfPath) {
            elements.pdfPath.value = pdf_path;
        }
    } catch {
        pdf_path = elements.pdfPath?.value.trim() || "";
    }

    if (!pdf_path) {
        throw new Error("Open a local file:// PDF or enter a PDF path.");
    }

    await saveState();
    return { pdf_path, page_no, language };
}

// -----------------------------------------------------------------------------
// CHROME STORAGE
// -----------------------------------------------------------------------------

function storageGet(keys) {
    return new Promise((resolve, reject) => {
        if (typeof chrome === "undefined" || !chrome.storage?.local) {
            resolve({});
            return;
        }
        chrome.storage.local.get(keys, (saved) => {
            if (chrome.runtime?.lastError) {
                reject(new Error(chrome.runtime.lastError.message));
                return;
            }
            resolve(saved || {});
        });
    });
}

function storageSet(payload) {
    return new Promise((resolve) => {
        if (typeof chrome === "undefined" || !chrome.storage?.local) {
            resolve();
            return;
        }
        chrome.storage.local.set(payload, () => {
            if (chrome.runtime?.lastError) {
                console.error("Could not save state:", chrome.runtime.lastError.message);
            }
            resolve();
        });
    });
}

async function loadSavedState() {
    try {
        const saved = await storageGet(CONFIG.storageKeys);
        if (elements.pdfPath) elements.pdfPath.value = saved.pdfPath || "";
        if (elements.pageNum) elements.pageNum.value = saved.pageNum || 1;
        if (elements.languageSelect && saved.language) {
            elements.languageSelect.value = saved.language;
        }
        if (Array.isArray(saved.glossaryCache)) {
            glossaryCache = saved.glossaryCache;
            renderGlossary(glossaryCache);
        }
    } catch (error) {
        console.error("Could not load saved state:", error.message);
    }
}

async function saveState() {
    await storageSet({
        pdfPath: elements.pdfPath?.value.trim() || "",
        pageNum: getCurrentPage(),
        language: getSelectedLanguage(),
        glossaryCache,
    });
}

// -----------------------------------------------------------------------------
// API CLIENT
// -----------------------------------------------------------------------------

async function requestApi(endpoint, options = {}) {
    let response;
    try {
        response = await fetch(`${CONFIG.apiBaseUrl}${endpoint}`, {
            ...options,
            headers: {
                ...(options.body ? { "Content-Type": "application/json" } : {}),
                ...options.headers,
            },
        });
    } catch (error) {
        throw new Error(`Cannot connect to Readro API: ${error.message}`);
    }

    const responseText = await response.text();
    let data = {};
    try {
        data = responseText ? JSON.parse(responseText) : {};
    } catch {
        data = { raw: responseText };
    }

    if (!response.ok) {
        const message =
            data.detail || data.message || `Request failed (${response.status})`;
        const error = new Error(
            typeof message === "string" ? message : JSON.stringify(message)
        );
        error.status = response.status;
        throw error;
    }

    return data;
}

function postJson(endpoint, body) {
    return requestApi(endpoint, {
        method: "POST",
        body: JSON.stringify(body),
    });
}

function getGlossary() {
    return requestApi(CONFIG.endpoints.glossary, { method: "GET" });
}

// -----------------------------------------------------------------------------
// GLOSSARY API
// -----------------------------------------------------------------------------

async function deleteGlossaryWord(word) {
    const cleanWord = String(word || "").trim();

    if (!cleanWord) {
        throw new Error("Invalid glossary word.");
    }

    console.log("[glossary] DELETE request for:", cleanWord);

    return requestApi(
        CONFIG.endpoints.deleteGlossaryWord,
        {
            method: "DELETE",
            body: JSON.stringify({
                word: cleanWord,
            }),
        }
    );
}

// -----------------------------------------------------------------------------
// RESPONSE DATA HELPERS
// -----------------------------------------------------------------------------

function getVocabularyData(response) {
    return response?.structured_output || response || {};
}

function getConceptData(response) {
    return (
        response?.structured_output ||
        response?.structured_summary_output ||
        parseJsonFenceFromContent(response?.content) ||
        response ||
        {}
    );
}

function extractGlossaryItems(response) {
    let entries = [];
    if (Array.isArray(response?.glossary)) entries = response.glossary;
    else if (Array.isArray(response?.words_meaning)) entries = response.words_meaning;
    else if (Array.isArray(response?.pipeline?.words_meaning)) {
        entries = response.pipeline.words_meaning;
    }

    return entries
        .map((entry) => {
            if (Array.isArray(entry)) {
                return {
                    word: String(entry[0] || "").trim(),
                    meaning: String(entry[1] || "").trim(),
                };
            }
            if (entry && typeof entry === "object") {
                return {
                    word: String(entry.word || entry.term || "").trim(),
                    meaning: String(entry.meaning || entry.definition || "").trim(),
                };
            }
            return null;
        })
        .filter((item) => item && item.word);
}

// -----------------------------------------------------------------------------
// VOCABULARY RENDERER
// -----------------------------------------------------------------------------

function renderVocabulary(response) {
    const data = getVocabularyData(response);
    const fragment = document.createDocumentFragment();
    const grammar = data.grammar_and_pronunciation || {};

    const header = createElement("div", "word-header");
    header.appendChild(createElement("h3", "word-header__title", data.word || "Vocabulary"));

    const meta = [grammar.part_of_speech, grammar.pronunciation].filter(Boolean).join(" | ");
    if (meta) header.appendChild(createElement("p", "word-header__meta", meta));
    fragment.appendChild(header);

    const langs = data.indian_language_meanings;
    if (langs && typeof langs === "object" && Object.keys(langs).length) {
        const section = createElement("section", "result-section");
        section.appendChild(createElement("h3", "result-section__title", "Indian Languages"));
        const grid = createElement("div", "language-grid");

        for (const [code, meaning] of Object.entries(langs)) {
            const card = createElement("div", "language-item");
            card.append(
                createElement("span", "language-item__name", LANGUAGE_NAMES[code] || code.toUpperCase()),
                createElement("span", "language-item__meaning", String(meaning))
            );
            grid.appendChild(card);
        }

        section.appendChild(grid);
        fragment.appendChild(section);
    }

    const meaning = data.meaning_in_context || data.simple_explanation;
    if (meaning) fragment.appendChild(renderSection("Meaning", meaning));
    if (data.example) fragment.appendChild(renderSection("Example", data.example));

    if (Array.isArray(data.synonyms) && data.synonyms.length) {
        const section = createElement("section", "result-section");
        section.appendChild(createElement("h3", "result-section__title", "Synonyms"));
        const chips = createElement("div", "chip-list");
        data.synonyms.forEach((synonym) => chips.appendChild(createElement("span", "chip", synonym)));
        section.appendChild(chips);
        fragment.appendChild(section);
    }

    elements.output?.replaceChildren(fragment);
}

// -----------------------------------------------------------------------------
// CONCEPT RENDERER
// -----------------------------------------------------------------------------

function renderConcept(response) {
    const data = getConceptData(response);
    const fragment = document.createDocumentFragment();

    const header = createElement("div", "word-header");
    header.appendChild(createElement("h3", "word-header__title", data.concept || "Concept Explanation"));
    if (data.takeaway) header.appendChild(createElement("p", "word-header__meta", data.takeaway));
    fragment.appendChild(header);

    if (data.definition) fragment.appendChild(renderSection("Definition", data.definition));
    if (data.explanation) fragment.appendChild(renderSection("How It Works", data.explanation));
    if (Array.isArray(data.key_points) && data.key_points.length) {
        fragment.appendChild(renderListSection("Key Points", data.key_points));
    }

    if (Array.isArray(data.examples) && data.examples.length) {
        const section = createElement("section", "result-section");
        section.appendChild(createElement("h3", "result-section__title", "Examples"));
        data.examples.forEach((example) => {
            const card = createElement("div", "example-card");
            if (example?.title) card.appendChild(createElement("div", "example-card__title", example.title));
            if (example?.description) {
                card.appendChild(createElement("p", "result-section__content", example.description));
            }
            section.appendChild(card);
        });
        fragment.appendChild(section);
    }

    if (Array.isArray(data.related_terms) && data.related_terms.length) {
        const formatted = data.related_terms.map((item) =>
            typeof item === "string" ? item : `${item.term}: ${item.meaning}`
        );
        fragment.appendChild(renderListSection("Related Terms", formatted));
    }

    if (Array.isArray(data.prerequisites) && data.prerequisites.length) {
        fragment.appendChild(renderListSection("Prerequisites", data.prerequisites));
    }

    if (fragment.childNodes.length <= 1) {
        const fallback =
            data.summary || data.answer || response?.content || JSON.stringify(response, null, 2);
        fragment.appendChild(renderSection("Explanation", fallback));
    }

    elements.output?.replaceChildren(fragment);
}

// -----------------------------------------------------------------------------
// GLOSSARY RENDERER
// -----------------------------------------------------------------------------

function updateGlossaryCounts(count) {
    if (elements.glossaryCount) elements.glossaryCount.textContent = String(count);
    if (elements.glossaryToolbarCount) {
        elements.glossaryToolbarCount.textContent = `${count} ${count === 1 ? "ENTRY" : "ENTRIES"}`;
    }
}

function renderGlossary(items, totalCount) {
    const count = typeof totalCount === "number" ? totalCount : items.length;
    updateGlossaryCounts(count);

    if (!elements.glossaryList) return;

    if (!items.length) {
        elements.glossaryList.replaceChildren(
            createElement("div", "empty-state", "No glossary entries found.")
        );
        return;
    }

    const list = createElement("div", "glossary-list");

    items.forEach((item) => {
        const row = createElement("div", "glossary-item");
        row.dataset.word = item.word;

        const openButton = createElement("button", "glossary-item__open");
        openButton.type = "button";
        openButton.dataset.action = "open";
        openButton.dataset.word = item.word;
        openButton.setAttribute("aria-label", `Look up ${item.word}`);
        openButton.append(
            createElement("span", "glossary-item__word", item.word),
            createElement("span", "glossary-item__meaning", item.meaning || "Click to explore this word.")
        );

        const deleteButton = createElement("button", "glossary-item__delete", "×");
        deleteButton.type = "button";
        deleteButton.dataset.action = "delete";
        deleteButton.dataset.word = item.word;
        deleteButton.setAttribute("aria-label", `Delete ${item.word} from glossary`);
        deleteButton.title = `Delete ${item.word}`;

        row.append(openButton, deleteButton);
        list.appendChild(row);
    });

    elements.glossaryList.replaceChildren(list);
}

// -----------------------------------------------------------------------------
// GLOSSARY DELETE HANDLER
// -----------------------------------------------------------------------------

async function handleGlossaryDelete(item, row, deleteButton) {
    const word = String(item?.word || "").trim();
    if (!word || deleteButton?.disabled) return;

    if (deleteButton) {
        deleteButton.disabled = true;
        deleteButton.textContent = "...";
    }
    row?.classList.add("is-deleting");
    setStatus("Deleting word", "loading");

    try {
        await deleteGlossaryWord(word);

        const targetKey = normalizeWordKey(word);
        glossaryCache = glossaryCache.filter(
            (entry) => normalizeWordKey(entry.word) !== targetKey
        );

        await saveState();
        renderGlossary(glossaryCache);
        setStatus("Word deleted", "success");
    } catch (error) {
        row?.classList.remove("is-deleting");
        if (deleteButton) {
            deleteButton.disabled = false;
            deleteButton.textContent = "×";
        }
        setStatus("Delete failed", "error");
        console.error(`Could not delete glossary word "${word}":`, error);
        showOutput(`Could not delete "${word}": ${error.message}`, "error");
    }
}


// -----------------------------------------------------------------------------
// GLOSSARY REFRESH
// -----------------------------------------------------------------------------

async function refreshGlossary() {
    setStatus("Refreshing", "loading");
    try {
        const data = await getGlossary();
        glossaryCache = extractGlossaryItems(data);
        await saveState();
        renderGlossary(glossaryCache, data?.total);
        setStatus("Glossary updated", "success");
        return data;
    } catch (error) {
        setStatus("Refresh failed", "error");
        if (elements.glossaryList) {
            elements.glossaryList.replaceChildren(
                createElement("div", "message message--error", error.message)
            );
        }
        throw error;
    }
}

// -----------------------------------------------------------------------------
// TAB MANAGEMENT
// -----------------------------------------------------------------------------

function setActiveTab(tabName) {
    for (const [name, tab] of Object.entries(elements.tabs)) {
        if (!tab) continue;
        const active = name === tabName;
        tab.classList.toggle("active", active);
        tab.setAttribute("aria-selected", String(active));
        tab.tabIndex = active ? 0 : -1;
    }

    for (const [name, panel] of Object.entries(elements.panels)) {
        if (!panel) continue;
        const active = name === tabName;
        panel.classList.toggle("hidden", !active);
        panel.hidden = !active;
    }

    if (elements.responseCard) {
        const showResponse = tabName !== "glossary";
        elements.responseCard.classList.toggle("hidden", !showResponse);
        elements.responseCard.hidden = !showResponse;
    }
}

// -----------------------------------------------------------------------------
// EVENT BINDING (bound once after DOMContentLoaded)
// -----------------------------------------------------------------------------

function bindEvents() {
    if (listenersBound) return;
    listenersBound = true;

    elements.tabs.vocabulary?.addEventListener("click", () => setActiveTab("vocabulary"));
    elements.tabs.concept?.addEventListener("click", () => setActiveTab("concept"));
    elements.tabs.glossary?.addEventListener("click", async () => {
        setActiveTab("glossary");
        try {
            await refreshGlossary();
        } catch {
            // Error already displayed in refreshGlossary.
        }
    });

    // Capture-phase delegation on glossaryList so cross clicks always fire first.
    elements.glossaryList?.addEventListener(
        "click",
        (event) => {
            const target = event.target instanceof Element ? event.target : null;
            if (!target) return;

            const deleteButton = target.closest(
                '.glossary-item__delete, [data-action="delete"]'
            );
            if (deleteButton && elements.glossaryList.contains(deleteButton)) {
                event.preventDefault();
                event.stopPropagation();
                event.stopImmediatePropagation();

                const row = deleteButton.closest(".glossary-item");
                const word = (deleteButton.dataset.word || row?.dataset.word || "").trim();
                console.log("[glossary] cross clicked:", JSON.stringify(word));
                if (!word) return;

                handleGlossaryDelete({ word }, row, deleteButton);
                return;
            }

            const openButton = target.closest(
                '.glossary-item__open, [data-action="open"]'
            );
            if (openButton && elements.glossaryList.contains(openButton)) {
                const row = openButton.closest(".glossary-item");
                const word = (openButton.dataset.word || row?.dataset.word || "").trim();
                if (!word) return;

                if (elements.wordInput) elements.wordInput.value = word;
                setActiveTab("vocabulary");
                elements.vocabularyButton?.click();
            }
        },
        true
    );

    elements.uploadButton?.addEventListener("click", async () => {
        setButtonLoading(elements.uploadButton, true, "ENRICHING...");
        setStatus("Processing", "loading");
        showOutput("Extracting page and building glossary...");

        try {
            const ctx = await resolvePdfContext();
            const data = await postJson(CONFIG.endpoints.prefetch, {
                pdf_path: ctx.pdf_path,
                page_no: ctx.page_no,
                language: ctx.language,
            });

            glossaryCache = extractGlossaryItems(data);
            await saveState();
            renderGlossary(glossaryCache, data?.total);

            setStatus("Enrichment complete", "success");
            showOutput(
                `Page ${ctx.page_no} processed successfully.\n` +
                `${glossaryCache.length} glossary entries received.`
            );
            setActiveTab("glossary");
        } catch (error) {
            setStatus("Enrichment failed", "error");
            showOutput(error.message, "error");
        } finally {
            setButtonLoading(elements.uploadButton, false);
        }
    });

    elements.vocabularyButton?.addEventListener("click", async () => {
        const word = elements.wordInput?.value.trim() || "";
        if (!word) {
            showOutput("Enter a word to look up.", "error");
            return;
        }

        setButtonLoading(elements.vocabularyButton, true, "LOOKING UP...");
        setStatus("Processing", "loading");
        showOutput(`Looking up "${word}"...`);

        try {
            const data = await postJson(CONFIG.endpoints.vocabulary, { prompt: word });
            renderVocabulary(data);
            setStatus("Lookup complete", "success");
        } catch (error) {
            setStatus("Lookup failed", "error");
            showOutput(error.message, "error");
        } finally {
            setButtonLoading(elements.vocabularyButton, false);
        }
    });

    elements.conceptButton?.addEventListener("click", async () => {
        const question = elements.questionInput?.value.trim() || "";
        if (!question) {
            showOutput("Enter a question about the concept.", "error");
            return;
        }

        setButtonLoading(elements.conceptButton, true, "EXPLAINING...");
        setStatus("Processing", "loading");
        showOutput("Generating concept explanation...");

        try {
            const query = new URLSearchParams({ prompt: question });
            const data = await postJson(`${CONFIG.endpoints.concept}?${query.toString()}`, {});
            renderConcept(data);
            setStatus("Explanation complete", "success");
        } catch (error) {
            setStatus("Explanation failed", "error");
            showOutput(error.message, "error");
        } finally {
            setButtonLoading(elements.conceptButton, false);
        }
    });

    elements.pdfPath?.addEventListener("change", saveState);
    elements.pageNum?.addEventListener("change", saveState);
    elements.languageSelect?.addEventListener("change", saveState);
}

// -----------------------------------------------------------------------------
// APPLICATION INITIALIZATION
// -----------------------------------------------------------------------------

async function initializeReadro() {
    hydrateElements();
    bindEvents();
    await loadSavedState();
    setActiveTab("vocabulary");
    setStatus("Ready", "idle");
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeReadro, { once: true });
} else {
    initializeReadro();
}
