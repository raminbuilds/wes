<img width="200" alt="Wes Logo" src="assets/icon.png" />

# Wes for Mac

Wes is a native macOS practice app for guitarists, with tools for tuning, ear training, jazz study, rehearsal, and keeping musical ideas together.

[Download Wes for Mac](https://raminbuilds.github.io/wes/) ·
[View the app source](https://github.com/raminbuilds/wes-app)

This repository contains the download website, its publishing workflow, and packaged Mac builds. The website runs in your browser. Download and install Wes to use the practice tools.

## ⬇️ Install or update Wes

Visit the download page for the latest release and system requirements.

1. Visit the download page and click **Download for Mac**.
2. Double-click the downloaded ZIP in Finder to extract `Wes.app`.
3. Quit Wes if it is running, then drag `Wes.app` into **Applications**. Choose **Replace** when updating an existing installation.
4. Open Wes from Applications. Allow microphone access when using guitar input, tuning, or recording.

Keep one installed copy in Applications to avoid duplicate app icons. Older builds can be kept as ZIP archives. Your saved content is stored separately under `~/Library/Application Support/Wes`.

> [!NOTE]
> The current builds are locally signed and have not been notarized by Apple. macOS may require approval in **System Settings → Privacy & Security** before opening Wes. Only approve a download if you trust its source.

## 🎸 What you can practice

- Tune your guitar with note and cents feedback.
- Practice intervals and fretboard listening with guitar input.
- Explore chords, movable voicings, and jazz guitar lessons.
- Rehearse with instrument choices, a mixer, and adjustable accompaniment.
- Follow Jazz Lock-in exercises or read the continuous syllabus.
- Set a metronome tempo, time signature, click sound, and beat accents.
- Keep local notes with formatting, attachments, screenshots, and recorded guitar ideas.

The included app has original practice studies. Other repertoire and melody playback depend on material imported into your local library. Pitch, chord, and timing feedback are practice estimates and depend on the input signal and setup.

> [!WARNING]
> Wes and this website are provided “as is,” without warranties of any kind.

## 🗂️ Website files

| File or folder | Purpose |
| --- | --- |
| `LICENSE` | MIT license for the website project |
| `page.html` | Template for website text and layout |
| `assets/` | Styles, scripts, logo, screenshots, and audio previews |
| `downloads/` | Built Mac ZIPs and optional release notes |
| `build.py` | Validates releases and generates the download page |
| `_preview/index.html` | Generated local page, ignored by Git |
| `test_site.py` and `tests/browser.cjs` | Download, link, layout and interaction checks |
| `.github/workflows/pages.yml` | Builds and deploys the website on pushes to `main` |
| `.gitignore` | Excludes generated output, caches, local environment files, and unpacked apps |

The workflow publishes a generated `_site/` directory. It does not compile the Swift application or commit the generated page back to the repository.

## 🔬 Preview the website locally

From the repository folder, use Python 3 to build and check the page.

```sh
python3 build.py
python3 test_site.py
```

Open `_preview/index.html` in your browser. Python builds a standalone preview with the local assets and downloads, then the checker verifies links, release order and checksums. The preview uses only the Python standard library.

The Pages workflow also runs [browser checks](tests/browser.cjs) at phone, tablet and desktop widths. To run them locally with Node.js, install Playwright and Chromium once using the commands in [pages.yml](.github/workflows/pages.yml), then run `node tests/browser.cjs _preview`.

Edit `page.html` to change website copy. Edit `assets/style.css` for styling and `assets/main.js` for interactions. Rebuild after changing the template or releases. Direct edits to `index.html` are overwritten by the build.

## 🔧 Configure GitHub Pages

The main website is available at **https://raminbuilds.github.io/wes/**. These steps are for maintainers configuring or repairing deployment, or setting up a fork.

1. Keep the website files at the repository root, including `.github/workflows/pages.yml` and `.gitignore`. If starting from the website ZIP, copy the contents of `Wes-Pages` into the repository.
2. Use the `main` branch, or update the workflow's branch setting to match your repository.
3. Open **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
4. Push your changes, or open **Actions → Publish Wes → Run workflow** and select `main`.
5. Wait for a successful run, then open the deployment URL. Forks will have their own URL.

If copying files in Finder, press **Command–Shift–.** to reveal hidden files. Use GitHub Desktop or Git for the release ZIPs because the current builds exceed GitHub's 25 MiB browser-upload limit. [GitHub file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

[GitHub Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

<a id="publish-a-new-wes-version"></a>
## ⬆️ Publish a new Wes version

Build and test the new Mac application before updating this website. The website publishes the ZIP you supply.

1. Give the app its new version number and build it. Use a stable numeric version such as `5.3` or `5.3.1`.
2. Package the app with `Wes.app` directly at the ZIP's top level. For version 5.3, name it `Wes-5.3-macOS.zip` and place it in `downloads/`.
3. Optionally add `downloads/Wes-5.3.txt` containing a short, plain-text changelog. Match the version spelling in the ZIP filename exactly.
4. Run `python3 build.py && python3 test_site.py`. Review the download link and release notes in the preview.
5. Commit the new files and push to `main` using GitHub Desktop or Git.
6. Wait for **Actions → Publish Wes** to finish successfully. Refresh the live website, check the displayed version, and try the download button.

For example, a release of Wes 5.3 would add these files.

```text
downloads/Wes-5.3-macOS.zip
downloads/Wes-5.3.txt
```

**The highest numeric version automatically becomes the main download.** No manual download-link changes are needed. Version 5.10 sorts after 5.9. Deployment takes time, and an already-open page may need refreshing.

The script checks the app identifier, embedded version, supported binary architecture, and ZIP integrity. It generates file sizes, minimum macOS requirements, and SHA-256 checksums. These checks do not replace testing the application or Apple signing and notarization.

Renaming an old ZIP does not create a new release. The filename must match the version inside the app. Keep one archive per version, and use a new version number for revised builds. Prerelease names such as `5.3-beta` are not supported by the current script.

The **Releases** section lists the ZIPs in `downloads/`. The **Added** date comes from the commit that added the ZIP, when Git history is available. GitHub Release snapshots belong in [wes-app](https://github.com/raminbuilds/wes-app/releases). A snapshot alone leaves the website download unchanged.

## ⚙️ Troubleshooting deployment

| Symptom | What to check |
| --- | --- |
| `Get Pages site failed` or `HttpError: Not Found` at `configure-pages` | Set **Settings → Pages → Source** to **GitHub Actions**, then re-run the failed workflow. |
| `Add a Wes Mac ZIP to downloads/` | Commit at least one valid Mac build under the root `downloads/` folder. |
| `Expected Wes-VERSION-macOS.zip` | Check the ZIP filename. Keep source archives and other ZIPs outside `downloads/`. |
| App version mismatch | Package the correct new build. Changing only the ZIP filename is insufficient. |
| Missing `Wes.app/Contents/Info.plist` | Check the archive structure. The app must be at the top level, without an enclosing release folder. |
| Duplicate version | Keep one ZIP per numeric version. `5.3` and `5.3.0` count as the same version. |
| The website still shows an older release | Confirm the push reached `main`, check the latest workflow result, and refresh the live page. |
| Local `--publish` build reports `_site` already exists | Use `python3 build.py` for normal preview. The deployment command expects a fresh `_site` destination. |

Open the failed job in **Actions → Publish Wes** and expand the red step for the actual error. A failed run does not replace an existing successful deployment. If no deployment has succeeded yet, the site will not be available.

## 🦾 Source code and maintenance

The open-source Swift application code, resources, tests and build instructions are in [raminbuilds/wes-app](https://github.com/raminbuilds/wes-app). See [Build from source](https://github.com/raminbuilds/wes-app#project) to create a Mac build.

For each iteration, commit the app changes in `wes-app`, then [publish the tested Mac ZIP](#publish-a-new-wes-version) in `wes`. Pushing source changes alone leaves the download unchanged.

Remove older ZIPs and their matching text files to trim the deployed archive, keeping at least one valid release. Git history retains previous binaries. Moving downloads to GitHub Releases is an option for a growing catalog, but requires changes to the website's build and download logic.

Update the installation notice in `page.html` and this README when signing, notarization, or system requirements change. Keep personal notes, recordings, and imported music libraries out of the website repository.

## 📄 License and third-party materials

The website project is open source under the [MIT License](LICENSE). You may use, copy, modify, and distribute the covered software, including commercially, subject to the license terms. Keep the copyright and permission notices with copies or substantial portions of the software.

The [Wes application source](https://github.com/raminbuilds/wes-app) is also available under the MIT License. Check that repository's license and notices when using or redistributing the app.

Some materials have their own rights or license terms. The MIT license for this repository does not replace those terms.

- **TinySoundFont** is included in the app under its own MIT license. Preserve its copyright and license notice.
- **GeneralUser GS** is included in the app under its own license. See its license file in the app source for its terms and the author's note about sample origins.
- **Music, imported charts, and melodies** may be subject to rights held by their respective creators. The app and website licenses do not grant rights to third-party music.
- **Wes branding and media**, including the logo, screenshots, and audio previews, should be checked for their applicable rights before reuse.

The downloadable app ZIPs include third-party components. Review the notices included with the app and source when redistributing them.

See the [Wes app credits](https://github.com/raminbuilds/wes-app#chart-format-and-credits) for more information about included and referenced materials.
