# Security notes

## Signing-key material previously committed

A file named `keys/recovery.pem` containing a PEM private-key structure was present in this public repository's history. It has been removed from the current branch tips, along with bundled test-key PEM files, but deleting a file from a branch does **not** erase it from Git history, existing clones, forks, caches, or downloaded archives.

Treat the former `keys/recovery.pem` material as publicly exposed and compromised. Do not use it for signing or any trust decision. If it was ever trusted by a boot chain or used outside this repository, replace the corresponding key material through the appropriate authorized process. Do not commit replacement private keys.

The bundled test-key files were test material and are not suitable for establishing device trust.

## Repository handling

- Keep private signing keys outside the repository (for example, in an offline key store or an appropriately protected CI secret store).
- Do not put private keys, passwords, tokens, or device-identifying secrets in commits or workflow logs.
- Branch-tip deletion does not purge Git history. A history rewrite would need a separate, deliberate review because it changes public refs and can disrupt forks and existing clones.
- The recovery image in this repository has not been validated on the tablet and is not approved for flashing.
