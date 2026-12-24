Could we add a small, runnable example for users who already have a test harness in another repository?

For example, a local CLI reads a synthetic settings file. It supports preview and apply modes, and two file format versions. **Preview must leave the file unchanged**, even if the command exits successfully.

Show how to:

1. Use adaptive ATE to cover pairs of mode, format version and optional settings.
2. Use the fuzzer to vary CLI arguments with a fixed seed.
3. Have the harness compare the file before and after, return a failure on an unexpected write, and replay one failing case.

A tiny fixture, a grid and the commands to run and replay locally would be enough. This would illustrate what the tools vary and what the target harness needs to verify.
