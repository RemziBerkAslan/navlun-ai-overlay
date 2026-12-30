# Third-party notices

The MIT license covers this project's own code, documentation and artwork. The portable build includes separately licensed software. Their terms remain in force.

| Component | Use | Terms and notices in the portable ZIP |
| --- | --- | --- |
| [CPython](https://www.python.org/) | Interpreter and standard library | PSF license and included notices in `licenses/Python.txt` |
| [Pillow](https://python-pillow.org/) | Rendering and local image comparison | MIT-CMU and bundled library notices in `licenses/Pillow-*.txt` |
| [PyInstaller](https://pyinstaller.org/) | Application bootloader | GPL with the PyInstaller bootloader exception in `licenses/PyInstaller-*.txt` |

The build uses the packages in [requirements-build.txt](requirements-build.txt). Only the project launcher is submitted for signing when signing is enabled. Other libraries retain their own signatures, if any.

The overlay uses Windows system APIs, the system runtime and locally installed Segoe fonts. Font files and the target application are not distributed. OpenAI, ChatGPT, Codex and Skydive are referenced for interoperability. Their names and marks belong to their respective owners. No endorsement is implied.
