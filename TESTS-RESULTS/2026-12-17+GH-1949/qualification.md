# GH-1949 full local check before final review

Ran `RELAY_SELF_SUFFICIENCY_SKIP=1 ./validate.sh` at `dbea8d77b3bb389f2da2a9bfcbe6357c8c7c23a8` in a separate disposable full clone on macOS. The push classifier selected tier 3 because an existing test changed. As in the standard pre-push hook, the optional live-agent call was disabled. Default parallel width 4, 389 pooled suites and 16 in the sequential lane, plus the Python layer and two final probes.

```text
passed: 408 / 408
exit 0
```

Before and after, HEAD matched the revision above, core.bare was false, origin fetch and push were https://github.com/HiQS-Labs/XYZ-forge.git and local user.email was unset. The comparison was byte-identical. Working tree clean after the run. Full local log SHA-256 `176bd2e82b8bf2551a237b70483292cab70217e2d6d8ba0ca7faa181ca1515c6`.

The scanner and fixture match the healthy and stalled checks. This result establishes the pre-review candidate only. The push hook must qualify the approved head separately.
