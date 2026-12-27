<img width="200" alt="Wes Logo" src="https://github.com/user-attachments/assets/e6319a40-6c02-406b-b56a-1498b4b26c57" />

# Wes for Mac

Open **index.html** to preview the page locally. Keep the assets and downloads folders beside it.

## Publish once

1. Create a dedicated GitHub repository with a main branch. A public repo works with GitHub Free. Everything in the published site will be public.
2. Use GitHub Desktop or Git to put the **contents** of this folder at the repository root. Include the hidden `.github/workflows/pages.yml` file. In Finder, press Command Shift . to show hidden files. The app ZIPs are too large for the browser uploader.
3. Commit and push to `main`. In the repository, open **Settings → Pages → Build and deployment** and choose **GitHub Actions** as the source.
4. Open **Actions → Publish Wes**. If the initial push ran before Pages was enabled, choose **Run workflow** on main. Open the deployment URL once the workflow succeeds.

[GitHub Pages workflow guide](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

## Ship a new version

1. Zip the built Wes.app with Wes.app at the top level of the archive. Put the ZIP in `downloads/`, for example `downloads/Wes-5.3-macOS.zip`. Use the app’s actual version number.
2. Optionally add `downloads/Wes-5.3.txt` with a short plain-text description of what changed.
3. Commit and push to main. The highest numeric version becomes the main download. Each earlier ZIP stays available in Releases while it remains in downloads.

The workflow checks the app identifier, version, binary architecture and ZIP integrity. It calculates file sizes and SHA-256 checksums. If the build fails, check the Actions log. The previous deployment stays online.

## Maintenance

- Run `python3 build.py` to refresh the local index.html preview. Actions builds its own copy on every push. Edit page.html for copy, assets/style.css for styling and assets/main.js for the audio player and screenshot tour.
- The included builds are locally signed. Update the installation notice in page.html when distributing notarized builds.
- Remove older ZIPs and matching text files to trim the live archive. Git history retains old binaries, so consider GitHub Releases for long-term storage as the catalog grows.

## Repository layout for Ramin

Use raminbuilds/wes for this website and raminbuilds/wes-app for the Swift project. The expected website address is https://raminbuilds.github.io/wes/ after Pages is enabled and deployment succeeds.

For the website, keep the complete contents of this folder at the repository root, including hidden files. Do not upload the enclosing Wes-Pages folder or the website ZIP itself.

```text
wes/
  .github/workflows/pages.yml
  .gitignore
  README.md
  build.py
  page.html
  index.html
  assets/
  downloads/
    Wes-5.2-macOS.zip
    Wes-5.2.txt
    Wes-5.1-macOS.zip
    Wes-5.1.txt
```

On GitHub's create-repository screen, use Public, README off, no generated gitignore and no license unless you have chosen one. This folder already provides README.md and .gitignore. A public repository alone does not make the project open source. Keep the description as “A practice assistant for jazz guitarists on macOS” until an appropriate license is added. Preserve third-party license notices in the app source and distributions.

After creating the empty wes repository, clone it using GitHub Desktop. Open the clone in Finder and copy this folder's contents into it. Press Command Shift . to include .github and .gitignore. In GitHub Desktop, commit with “Publish Wes download page” and click Push origin. Enable Pages with GitHub Actions as described above.

For wes-app, extract the latest source archive and copy the contents of its Wes folder into the cloned repository. Include Package.swift, BuildApp.sh, Wes.xcodeproj, Sources, Resources, Tests, Tools, README.md and the supplied .gitignore. Preserve all bundled license files. Keep .build, dist, DerivedData and personal Xcode settings out of version control using that gitignore. Do not copy your Application Support folder, personal notes, recordings or imported music library into either repository.

For each iteration, update the files in wes-app with the new source and commit them. Add the corresponding built Mac ZIP to wes/downloads, add an optional matching text changelog, commit and push. The website does not compile the Swift app. The ZIP's name must match its embedded app version, so renaming an old ZIP does not create a new version.

Wait for Actions → Publish Wes to succeed, then refresh the live page and check the version under Download for Mac. Deployment is automatic but is not instantaneous. Cached or already-open pages may need a refresh. A failed build leaves the previous deployment online. No manual link editing is needed.
