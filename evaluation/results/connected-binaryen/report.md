# Connected Clean-Room Evaluation: Binaryen

## Where does `wasm-opt` write the optimized file?

[Line 504 of `wasm-opt.cpp`][write] sends the transformed module to the writer.
For binary output, [the writer serializes the module and saves the buffer][binary].

## Evidence

Browserbase suggested where to look. These links show the code at Binaryen
revision `55dff6b` for a run with optimization passes and an output file.

| Step | Source |
| --- | --- |
| Read the input | `wasm-opt` [parses the arguments][parse] and [reads the file][read]. |
| Select passes | [`runPasses`][start] calls [the pass builder][build], which queues named passes and expands optimization levels. |
| Run them | The runner [looks up each named pass][lookup], then [groups function passes and runs module passes separately][normal]. |
| Check the result | [`wasm-opt` validates the module when enabled][start]. [Debug mode][debug] can also validate each pass. |
| Write the file | [The output call][write] [forwards the filename][forward] to [`ModuleWriter`][select]. For binary output it [calls the serializer][binary], which [writes the header and sections][sections]. |

[parse]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/tools/wasm-opt.cpp#L293
[read]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/tools/wasm-opt.cpp#L318-L328
[start]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/tools/wasm-opt.cpp#L424-L433
[build]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/tools/optimization-options.h#L399-L448
[lookup]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/passes/pass.cpp#L806-L813
[normal]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/passes/pass.cpp#L944-L990
[debug]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/passes/pass.cpp#L914-L930
[write]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/tools/wasm-opt.cpp#L494-L505
[forward]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/tools/tool-options.h#L270-L274
[select]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/wasm/wasm-io.cpp#L182-L188
[binary]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/wasm/wasm-io.cpp#L140-L166
[sections]: https://github.com/WebAssembly/binaryen/blob/55dff6b2430aee4fee7e5cf748af07222b079742/src/wasm/wasm-binary.cpp#L53-L78

**Citation correction, December 11, 2026.** The original links showed help
text, the debug branch and writer setup. The links above now include the
calls they describe. The July 28 run and its recorded score are unchanged.

## Recovery Log

Browserbase Cloud Search worked. Fetching a complete GitHub source page returned
an oversized response that was truncated by the host, so the run did not treat
it as proof. It recovered through a different source family: a fresh shallow
clone and direct source inspection.

Devin was not exposed as a callable route in this host. It was skipped and did
not block the public-source verification path.

## Counter-Review

The strongest alternative was a fully public run using GitHub search or a direct
clone from the start. It would win when hosted discovery is unavailable, cost is
restricted, or the likely source files are already known. The connected route
won narrowly here because it found the relevant files quickly; the final
technical confidence still comes from source.

## Unresolved Lines

- The trace covers the normal `wasm-opt` pass and output path, not every fuzzing,
  convergence, or exception-translation branch.
- No local Binaryen build or live `.wasm` transformation was executed.
- Devin-specific repository Q&A remains untested in this host.

## Confidence

The original reviewer assigned **92/100** for confidence in this source
trace. The score is a judgment. This run measured no success rate.

## Setup Readiness

Browserbase was selected only because it was configured and relevant to hosted
discovery. The same task remains completable without it. No new install command
is recommended by this evaluation.
