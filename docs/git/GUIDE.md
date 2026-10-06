# Git/Github Guide
This guide should explain most of what you need to know for how to work with git and Github as a team. The methods described here are apparently are apparently more or less the standard methods for contributing as a team to a shared project.

Here's the overview: you have a copy of the code/repository on your computer. When you want to change something, you create a "branch" (a seperate version of the code you can modify at will), and change that however you'd like. Once you've completed your change (hopefully meaning everything works, more or less), you push or "publish" your branch so that everyone can see it, and create a Pull Request on github. A PR (pull request) is essentially asking to take your branch (personal version of the code with your changes) and merge it into the actual, shared code we can all access. We can talk about how we want to handle things with PRs, but my suggestion is that at least one other person should take a look at the PR and see if everything looks good (make any suggestions if needed), then they press the big green "Merge" button to "accept" the changes once things are good. Viola, changes have now been made to the shared code, in an organized way, hopefully with minimal headaches.

I've tried to show how to do each specific step below, including how to do things with either A) commands in the terminal, or B) The correct menus in VS Code. I might've missed something or put something down wrong, so please let me know if you run into any issues.

## Getting the Code/Cloning the repository
#### Terminal
Run one of the following commands, depending on which method you're using to access the repository.
HTTPS
```bash
git clone https://github.com/JohnTWilkinson/unnamed-shop-manager.git
```

SSH
```bash
git clone git@github.com:JohnTWilkinson/unnamed-shop-manager.git
```

GitHub CLI
```bash
gh repo clone JohnTWilkinson/unnamed-shop-manager
```

#### VS Code
From the start menu/a blank explorer window, press one of the "Clone Repository" buttons.
![VS Code screenshot showing clone buttons](../res/img/VS-Code-Clone.png)


Copy and paste the github URL (https://github.com/JohnTWilkinson/unnamed-shop-manager.git) into the prompt and press enter.
![VS Code screenshot showing clone URL](../res/img/VS-Code-Clone-URL.png)

Your system's file explorer will open and let you choose a location to place the code. Put it somewhere you'll remember, hopefully with your other programming projects that you've hopefully been organizing.... right?

VS Code will ask if you want to open the code/repository, press one of the "Open" buttons if you want to start working on it.

![VS Code screenshot showing open repo prompt](../res/img/VS-Code-Open-Repo.png)

## Working on the Code
### Branching
Whenever you want to work on something in the repository, you need to make a **branch**. A branch is a seperate version of the code that you can work on as much as you like, without affecting the shared code, called the **main branch**. This is to make sure everything is clean and working, and no on is working on the same piece of code simultaneously and breaking things. 

**Please do not commit or push directly to the main branch. I'm not sure what will happen, but I know it'll be a hassle and I don't think anyone wants to find out what does happen.**

Each branch should ideally be its a neat, self contained feature or fix. Try not to make a branch to work on several things at once.

*Do* try to name your branches with something descriptive, I think something like this would work well:

- feature/add-website
- bugfix/crash-when-completing-invoice
- documentation/commenting-database-functions

### Creating a Branch
**Before you create a branch**, make sure you are currently working on the **main** branch, and that your copy of main on your machine is up to date with the actual one on Github.

#### Terminal
**TLDR**
```bash
git switch main
git pull
git switch -c branch_name
```

---
<br>
<br>

First, check if you're on main by running:
```bash
git status
```
You should see "On branch main" right at the top.
If you aren't on main, run:
```bash
git switch main
```

<br>

---

<br>

Once you're on main, make sure your copy is up to date by running:
```bash
git pull
```

<br>

---

<br>

Once all the above bookkeeping is done, run the following to create and switch to a new branch:
```bash
git switch -c branch_name
```

You are now working on your seperate branch, and any changes you make, stage, and commit will be applied to that branch, not main.

#### VS Code
Check if you're on main by looking in the bottom left corner:
![VS Code screenshot showing how to check your branch](../res/img/VS-Code-Branch-Check.png)

If you aren't on main (in the below screenshot you're on "example-branch"), press the branch button, and switch to main in the menu that pops up.
![VS Code screenshot showing how to switch branches](../res/img/VS-Code-Branch-Change.png)

Make sure your copy of main is up to date by pressing the **pull** button in the source control panel. **Note** that the source control panel is also where you will be doing a lot of other work, such as adding changes, commiting, and pushing.
![VS Code screenshot showing how to pull from main](../res/img/VS-Code-Pull-Main.png)

You can now create your branch by pressing the button in the bottom left, selecting create branch, inputting a name, and pressing enter.
![VS Code screenshot showing how to create a branch](../res/img/VS-Code-Create-Branch.png)
![VS Code screenshot showing a branch being named](../res/img/VS-Code-Branch-Naming.png)

### Making Changes
This stage in the process should be fairly familiar, as its pretty much the same as working alone.

**Change the code, fix your bugs, add your features, do whatever you planned to do with this branch.**

Once you're done, you need to stage and then commit your changes so that git, github, and the rest of the team know about them.

You can stage and commit everything all at once once you're finished, but if your branch is fairly large (say, creating the website for the project), try to split it up into various bite sized commits. ("Added backend", "connected with database", "first working website", "styling", etc).

#### Terminal
Stage the files you changed, either individually with the first command, or all at once with the second.
```bash
git add <filename>
git add .
```

Commit your changes with:
```bash
git commit
```
This will open your text editor to let you write a message describing the commit (the changes you made).

If you want to just write the message in the terminal, do:
```bash
git commit -m "This is a description of the changes."
```

#### VS Code
After making your changes. You need to stage (tell git what changes you want tracked), write a message describing the changes, and commit (package and save the changes to git/github). 

To do this, make sure you're in the **Source Control** panel, and then follow the steps below as shown in the screenshot.
1. Stage all your changes.
2. Write a message describing the changes you made.
3. Commit your changes.

![VS Code screenshot showing how to stage &commit changes](../res/img/VS-Code-Stage-Commit.png)

Note that you can also stage and unstage individual files by pressing the + or - buttons next to them in the source control panel. You can do this if you changed a file that's not related (and not needed) for the current change/commit. Unstaged files won't be "saved" (commited) to git/github.

### Pushing Your Branch
Once you want the rest of the team to be able to see your changes (such as to merge them into main), you need to push/publish your branch.

#### Terminal
When you push for the first time, git might need to be told which "remote" to push to by default, so to push your branch/changes for the first time, run:
```bash
git push -u origin your_branch_name
```
In the future, you can just do:
```bash
git push origin your_branch_name
```

Or alternatively, run:
```bash
git push origin HEAD
```

To automatically push the name of the current branch you're on.

#### VS Code
Press the "Publish Branch" button in the Source Control panel.
![VS Code screenshot showing the publish branch button.](../res/img/VS-Code-Publish-Branch.png)

## Working With Pull Requests
If you've been following the rest of the guide, note that at this point your code *is not* actually in the main branch. The github repository has all your code saved in a separate branch. The team can see it, github knows about it, but it hasn't been "merged" into main.

To merge your branch's code into the main branch's code, you need to open a **pull request** (PR) in the github repository. A pull request is creating a "ticket" to ask to merge a branch into main. When you make a pull request, **someone else should review and merge it.** Having someone else to glance over your code and make sure everything is clean, working, etc. should help keep things neat, ordered, and structured.

### Creating a Pull Request
#### Easy

---

If you've just pushed/published your branch, github will have a handy dandy button to start a Pull Request for it on the main page, you can press that to get started:
![Github screenshot showing the easy to access create pull request button](../res/img/Github-Create-PR-Easy.png)

#### Hard

---

Alternatively, if you don't see this button (maybe you pushed your branch a while back), switch to your branch using the drop down on github:
![Github screenshot showing how to switch branches](/img/Github-Switch-Branch.png)

Then, press the contribute button, followed by the "Open Pull Request" button.
![Github screenshot showing the hard way to create a pull request](../res/img/Github-Create-PR-Hard.png)

---
---
---

After you've done one of the above processes, you should be presented with a page where you can write and create the pull request.

To do this, write a title and a description, and then press "Create pull request".

The title should be a short, clear summary of what changed ("Added first GUI iteration"), while the description should be much more detailed, hopefully including things like:
- What changed
- Why
- What tests were done
- What issues were fixed
- What still needs work
- Screenshots (if applicable)

![Github screenshot showing how to write a pull request](../res/img/Github-Create-PR-Page.png)

And you're done! A pull request has been submitted, and someone should *hopefully* review it fairly soon and merge it into main. Your pull request should look something like the following:
![Github screenshot showing a successfully created pull request](../res/img/Github-PR-Created.png)

### Reviewing a Pull Request
If you've been following the rest of the guide... your code still isn't in main yet...

Once a pull request has been created, someone else needs to review and press the big shiny "Squash and Merge" button to *actually*, finally merge your code into main.

To start reviewing a pull request, press the "Files Changed" tab to view the changes that this PR made.
![Github screenshot showing where to find the files changed page on a PR](../res/img/Github-PR-View-Files.png)

This page is essentially a file browser where you can view the changes that have been made. It's fairly complicated, and I would suggest exploring, but the main thing to know is that you can put comments on files or lines of code to suggest changes or make comments about improvements. Hover over a line to comment on it. I would suggest exploring this page a bit, since there seem to be a lot of handy features, more than I can screenshot neatly here. Here are some examples:

- Hover over a line of code and press the blue *"*+*"* button to make a comment on that line of code. Press "Start review" or "Add review comment" to add it to your review. The "comment" button will just make a standalone comment in the PR, without a review.
- Hover over a line of code and press the drop down on the right to add a comment as above, or "suggest a change".
- Press the Comment bubble button on the top of a file to add a comment to the entire file, instead of just one line.
- Each file has a "viewed" checkmark so you can keep track of what files you've looked at. There's a tracker near the top to show you how many files you've looked at out of the total.


If you want to actually test the code in the PR, see **Testing a Pull Request** below.

---

**When you're done reviewing**, press the "Submit review" button to create a comment and finish your review. You can do one of three things with this review:

- **Comment**: Just give general advice, not actually "approving" the PR, just making a comment with your inline comments. Does not approve the PR.
- **Approve**: Give the A-okay to merge the PR into main.
- **Request changes**: Suggest changes before merging the PR. Does not approve the PR.

Then, press "Submit review".

![Github screenshot showing how to review a PR](../res/img/Github-PR-Review.png)

### Testing a Pull Request
If you want to get the code from a pull request and test it on your machine, all you have to do is **save whatever work you have first with a commit**, and then switch your branch to the branch listed in the top of the pull request. 

#### Terminal
```bash
git switch <PR_branch_name>
```

#### VS Code
On step 2 in the image, choose the branch in the PR.
![VS Code screenshot showing how to switch branches](../res/img/VS-Code-Branch-Change.png)

---
---

Once you've switched branches, you now have their code and are working on that branch. You can run and test the code, and theoretically you can make changes, commit, and push them like usual if you want, though try not to step on other people's toes.

### Merging a Pull Request
Once a pull request has bene reviewed by someone other than the person who wrote it, it can be merged. Hopefully, there aren't any merge conflicts, and you can just press the big shiny **"Squash and Merge"** button at the bottom of the PR discussion page.

![Github screenshot showing how to merge a PR](../res/img/Github-PR-Merge.png)

You can edit the commit message that will merge the branch with main, and optionally add a description. Once you're done, press "Confirm squash and merge".

![Github screenshot showing how to complete a PR merge](../res/img/Github-PR-Complete-Merge.png)

Then, press "Delete branch" to get rid of the branch your code was in (its okay to do this now becuase its all been merged into the main branch, right now its just cluttering up the git history. If you don't think you should be deleting it for some reason you can ask about it).

![Github screenshot showing how to delete a branch](../res/img/Github-PR-Delete-Branch.png)
