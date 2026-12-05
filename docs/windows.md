# Windows x64 preview

The GitHub Actions Windows preview build creates a portable command-line executable using PyInstaller and runs basic executable smoke tests. A passing workflow provides a temporary downloadable artifact to signed-in GitHub users with access. It is not an official release.

Extract the artifact to a folder and open PowerShell there.

    .\LocalAI-Doctor.exe --version
    .\LocalAI-Doctor.exe --lang es
    .\LocalAI-Doctor.exe --json --share-safe

Verify the SHA-256 against the included SHA256SUMS.txt:

    Get-FileHash .\LocalAI-Doctor.exe -Algorithm SHA256

A matching checksum detects corruption but is not a digital signature. The preview is unsigned; do not bypass security warnings. If your system blocks it, use the Python source version. No administrator access is required by design. Only use trusted repository builds.

No Python installation is needed for the bundled executable. Ollama and LM Studio remain optional. This preview targets Windows x64, not ARM64.

Report a bug only after reviewing your report. Share-safe mode removes model identifiers and CPU/GPU names, but hardware details may still identify a device.
