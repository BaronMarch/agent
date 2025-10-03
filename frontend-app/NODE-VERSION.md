
# Recommended Node version

This project is tested with Node.js 20 (LTS). To use the recommended, pinned version locally, install and use nvm:

```bash
# install nvm (if not installed) - follow https://github.com/nvm-sh/nvm#install--update-script
# install and use the pinned version
nvm install 20.19.0
nvm use 20.19.0
# set as default
nvm alias default 20.19.0
```

If you already have a different Node version (for example v24) and want to migrate global packages to the new version, you can reinstall packages from the old version:

```bash
# reinstall global packages from another installed version (example: 24.9.0 -> 20.19.0)
nvm install 20.19.0 --reinstall-packages-from=24.9.0
```

CI has been updated to use Node 20. If you need a different version for compatibility, update `.nvmrc` and the CI workflow accordingly.
