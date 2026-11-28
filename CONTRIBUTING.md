# Contributing to the Bridge Health Predictor Project
 
This outlines how to propose a change to Bridge Health Predictor Project.
 
### Fixing typos
 
Small typos or grammatical errors in documentation may be edited directly using
the GitHub web interface, so long as the changes are made in the _source_ file.
 
*  YES: you edit the Quarto source file `src/bridge_health_report.qmd`.
*  NO: you edit the rendered `src/bridge_health_report.html` or `pdf`.
### Prerequisites
 
Before you make a substantial pull request, you should always file an issue and
make sure someone from the team agrees that it's a problem. If you've found a
bug, create an associated issue and illustrate the bug with a minimal 
[reprex](https://www.tidyverse.org/help/#reprex).
 
### Setting up the project
 
We develop inside the same Docker container that is used to run the analysis,
so everyone works with the same versions of Python, Quarto and every package.
Start by following the [Usage section of the README](README.md#usage), which
covers installing Docker, cloning the repository, making an ssh key and
downloading the image. Run all the commands below from the root of the repository.
 
### Working in the container
 
We edit and run the code by connecting Positron to the container over ssh.
The repository folder on your computer is shared with the container at
`/workspace`, so any file you change in the container also changes on your
computer, and the other way around.
 
<details>
<summary><strong>Before your first connection</strong></summary>
 
1. Install [Positron](https://positron.posit.co/download.html) on your computer.
   It comes with the **Remote SSH** feature built in, which connects to the container, so there is no extension
   to install.
2. Check that you have an ssh key at `~/.ssh/id_ed25519.pub` and that you have
   run `docker compose pull`, as described in the [Usage section of the README](README.md#usage).
3. On your own computer (not inside the container), check that Git knows your
   name and email:
   ``` bash
   git config --global user.name
   git config --global user.email
   ```

   These should print your name and the email address of your GitHub account. If either prints nothing, set both values:
 
   ``` bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```
 
   `docker-compose.yml` shares your `~/.gitconfig` with the container
   (read-only), so commits you make inside the container are recorded under
   your name. This is why the settings have to be made on your own computer.
</details>

<details>
<summary><strong>Each time you work on the project</strong></summary>
 
1. In a terminal, in the root of this repository, start the container in the background:
``` bash
docker compose up -d
```
 
   Running `docker compose ps` should show `analysis-env` as running.
2. In Positron, open the Command Palette (`Cmd+Shift+P` on Mac,
   `Ctrl+Shift+P` on Windows. 
3. Type and run **Remote SSH: Show Remote Menu**, then choose **Connect to Host**.
4. Type `root@localhost:2222` and press Enter. A new Positron window opens.
   * If Positron asks for the platform of the remote host, choose **Linux**
   * If it asks whether to trust the host's fingerprint, choose **Continue**.
   * The first time you connect, Positron installs its server inside the
   container, which can take several minutes.
5. **Open the project folder.**
   The bottom left corner now shows `SSH: localhost:2222`,
   but the Explorer says **No folder opened** and the terminal starts in `/root`, which has no project files. That is normal.
   * Click **Open Folder** in the Explorer.
   * Delete what is in the path box at the top of the window, type `/workspace`, and click "ok" (you may need to click "ok" a few times before this works).
   * The window reloads, and the Explorer shows **WORKSPACE [SSH: LOCALHOST:2222]** with the project files.
6. **Pick the Python interpreter** (check this every time).
   * Click the interpreter button at the top right of the window.
     The **Running Interpreter Sessions** menu only lists sessions that are already running
     (such as `/usr/bin/python3`, the container's system Python: not this one).
   * Click **New Console Session...** and pick
     **Python 3.x (uv: dsci-522-project-template-breast-cancer-predictor)**,
     with the path `/opt/venv/bin/python`. This is the environment built from `uv.lock`.
   * If it isn't in the list, run **Python: Select Interpreter** from the Command Palette,
     choose **Enter interpreter path...** and type `/opt/venv/bin/python`.
   * Don't pick `/workspace/.venv`: that is an environment from your own computer,
     and it doesn't run in the container.
   * To check, run `import sys; print(sys.executable)` in the Console.
     It should print `/opt/venv/bin/python`.
7. Work as usual. The terminal, the Console and the **Render** button in this window all run inside the container.
8. When you are finished, close the Positron window, then stop and remove the container from a terminal on your computer:
 
``` bash
docker compose down
```
 
</details>
 
<details>
<summary><strong>Troubleshooting</strong></summary>
 
* **`~/.ssh/id_ed25519.pub` or `~/.gitconfig` is a folder:** Docker creates an empty folder when the file it is meant to share does not exist yet. Run `docker compose down`, delete the folder, create the key or set your Git name and email as described above, and start the container again (see the [README](README.md#usage)).
* **Positron asks for a password:** the container cannot find your public key.
  Check that your key is named exactly `id_ed25519.pub` and is in `~/.ssh/`.
* **"Remote host identification has changed":** this happens after switching
  to a new image. Run `ssh-keygen -R "[localhost]:2222"` and connect again.
* **"Port 2222 is already in use":** another program is using the port. Change the first `2222` in `docker-compose.yml` to another number, such as `2223`, and connect to that port instead. Don't commit this change.
* **Linux laptops:** ssh refuses the key because the file belongs to you, not `root`.
  Remove the `#` from the `StrictModes no` line in the `Dockerfile` and push, so the workflow publishes a fixed image.
* **GitHub asks you to sign in when you push from the container:** sign in
  once in the browser window Positron opens, and it will remember you.

</details>

To re-run the analysis and render the report without opening the container:

``` bash
docker compose run --rm analysis-env uv run quarto render src/bridge_health_report.qmd
```
 
### Adding or updating a package
Create a new branch, and add the package with `uv add <package>==<version>`. This pins the version in `pyproject.toml` and
updates `uv.lock`. Then commit the changed `pyproject.toml` and `uv.lock` together and push them.
 
GitHub Actions then builds a new image, publishes it to Docker Hub, and commits the new `sha-` tag to the `image:` line of `docker-compose.yml` on your branch. You can follow the build in the **Actions** tab. When it finishes, pull that
commit and download the new image:
 
``` bash
git pull
docker compose pull
```
 
Then merge the branch into `main` in a pull request. 
 
### Publishing the report
The report on GitHub Pages is a copy of the rendered report, stored in `docs/index.html`. Rendering alone does not update the website, so each time you re-render the report, copy it into `docs/` and commit both files and push:
 
``` bash
cp src/bridge_health_report.html docs/index.html
```
 
The website updates a minute or two after the pull request is merged into `main`.
 
### Pull request process
 
* Create a Git branch for each pull request (PR). Do not commit directly to `main`.
* Give a descriptive branch name like `fix-contributing.md` or `add-new-eda`
* Keep each branch small and independent
* Before opening the PR, render the report in the container
   (`docker compose run --rm analysis-env uv run quarto render src/bridge_health_report.qmd`)
   to check that the analysis still runs from start to finish.
* Open a PR into `main` and describe what changed and why.
   Link the related issue (e.g., "Closes #12").
* At least one other team member must review and approve the PR before it is merged.
   The reviewer, not the author, merges it.
* New code should follow the PEP8 [style guide](https://peps.python.org/pep-0008/).

### Code of Conduct
 
Please note that this project is released with a [Contributor Code of
Conduct](CODE_OF_CONDUCT.md). By participating in this project you agree to
abide by its terms.
 
## AI Policy
 
AI assistance is welcome, and so is needing help; submitting code you haven't read
is not.
 
Disclose your AI use, understand and be able to explain anything you
submit, stay in the conversation after you open a pull request, and don't let an AI
agent open one on its own.
 
### Scope
 
"AI" herein refers to generative AI tools like large language models (LLMs)
that can generate, edit, and review software code, create and manipulate
images, or generate human-like communication.
 
### Responsibility
You are responsible for any code you submit to this repository, regardless
of whether it was manually written or generated by AI. You must understand and be able
to explain both the code you submit and the existing related code; submitting a patch
you cannot explain yourself is not acceptable.
The explanation must be yours, though you may use AI to translate or copy-edit it.
 
### No autonomous AI agent contributions
 
The use of an AI agent that writes code and then submits a pull request
autonomously is not permitted. A human must check any generated code and open
the pull request themselves.
 
### Disclosure
 
You must disclose whether AI was used in developing in your pull request description. If AI was used, 
document which tool(s) and version(s), how they were used, and what code or text is 
AI generated. We will ask you to complete the disclosure before review.
 
Disclosure helps reviewers give your contribution appropriate attention, and keeps
review transparent.
 
### Engagement
 
Our [code of conduct](CODE_OF_CONDUCT.md) guarantees you a respectful review whatever
you submit. Depth of engagement (mentoring, design discussion, patient iteration) is
reciprocal, and we will politely decline it when a pull request's author doesn't
respond to questions about their change. Failing CI, missing tests, and asking for help are never reasons
to close a pull request; an unanswered "can you explain this change?" is.
 
### Copyright
 
All code in this repository is released under the MIT license.
Contributors to this repository license their code under the same license when it is
included into Bridge Health Predictor's version control repository. That means contributors must
own the copyright of any code submitted to this repository or must include the
MIT-compatible open source license(s) associated with the submitted code
in the patch. Code generated by AI may infringe on copyright and it is the
submitter's responsibility to not infringe. We reserve the right to reject any pull
requests, AI generated or not, where the copyright is in question.
 
### Communication
 
When interacting with developers (forum, discussions,
issues, pull requests, etc.) do not use AI to speak for you, except for
translation or grammar editing. The conversation is where understanding and
relationships come from.
 
### Attribution
 
These contributing guidelines were adapted from the [Breast Cancer Predictor contributing guidelines](https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor/blob/main/CONTRIBUTING.md).
 
These AI policy guidelines were adapted from [earthaccess](https://earthaccess.readthedocs.io/en/latest/contributor/ai-policy/).
 