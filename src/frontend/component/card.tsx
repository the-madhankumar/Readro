export function Card({id, name, progress, pages_done}: {id: string, name: string, progress: number, pages_done: number}) {
    return (<div
                        key={id}
                        className="flex flex-col overflow-hidden rounded-xl border bg-card"
                    >
                        <div className="flex h-48 items-center justify-center bg-muted">
                            <h2 className="max-w-[80%] text-center text-2xl font-bold">
                                {name}
                            </h2>
                        </div>

                        <div className="flex flex-1 flex-col gap-4 p-5">
                            <div>
                                <h3 className="text-lg font-semibold">
                                    {name}
                                </h3>
                                <p className="text-sm text-muted-foreground">
                                    {pages_done} pages completed
                                </p>
                            </div>

                            <div className="flex flex-col gap-2">
                                <div className="flex justify-between text-sm">
                                    <span className="text-muted-foreground">
                                        Reading progress
                                    </span>
                                    <span className="font-semibold">
                                        {progress}%
                                    </span>
                                </div>

                                <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
                                    <div
                                        className="h-full rounded-full bg-primary transition-all"
                                        style={{
                                            width: `${progress}%`,
                                        }}
                                    />
                                </div>
                            </div>

                            <button className="mt-auto w-full rounded-lg bg-primary px-4 py-2.5 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90">
                                Read Now
                            </button>
                        </div>
                    </div>
    )
}