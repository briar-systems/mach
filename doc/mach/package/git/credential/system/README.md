[mach](../../../../README.md) / [package](../../../README.md) / [git](../../README.md) / [credential](../README.md) / **system**

# mach.package.git.credential.system

The directory's root module is [`mach.package.git.credential.system`](../system.md).

| Module | |
| :--- | :--- |
| [`darwin`](darwin.md) | the macOS keychain, where git's osxkeychain helper keeps an internet password for the https host, read with SecItemCopyMatching |
| [`none`](none.md) | a host whose own credential store mach does not read |
| [`windows`](windows.md) | the windows credential manager, where git's credential helpers keep the generic credential `git:https://<host>` |

