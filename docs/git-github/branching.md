# Branching
A **branch** is more or less a seperate version or copy of the code, in the same repository, with its own history. By default, there is only one branch, called **main**. Branches quite plainly have a tree analogy, and in this analogy, main is the trunk.

A branch can have seperate commits made to it, that do not affect the rest of the code/branches, and neither do commits made in other branches affect the branch in question.

Consider the example described in the diagram below.

![Image showing how git branches and history work.](../res/diagrams/Git-Branch-History.png)

In this example, the current version of main has all the features and changes made in Commits 1-4, but none of the ones from Commit A or B.

Similarly, Branch A has features and changes from Commit 1 and 2, as well as A and B. Branch A has none of the features/changes from Commit 3 or 4.

Note that when Branch A was first created, it only had the features from Commit 1 & 2. Commit A and B were then added on top.

## Use Cases
### Collaboration
We primarily use branches so that when someone wants to make changes, they're not going to affect main directly with their commit, because that can cause headaches when two people try to make changes at the same time, and it means that main is constantly in flux and changes, when it should be fairly stable and reliable (the "trunk").

### Experiments
If an individual or group of individuals want to experiment on the code, or work on a very large, extra feature on the side, a branch can be created for it. This keeps unnecessary experiments or large, work in progress features seperated in their own version.

## Switching Branches
You work on one branch at a time on your repository on your device. If you want to work on a different branch, you have to tell git to switch your repository over to it.

Follow the instructions below for your workflow (Terminal or VS Code) to switch branches.

### Terminal
Run the following command:
```bash
git switch <branch name>
```

### VS Code
To switch branches:
1. Click the branch button in the bottom left corner. It shows the name of your current branch.
2. Click the branch you want to switch to in the popup menu.

In the below example, you are switching from a branch named "example-branch", back to the main branch.

![](../res/img/VS-Code-Branch-Change.png)

## Creating Branches
When creating a branch, git will "branch off" from whatever branch you are currently on. If you create a branch while on main, the branch will inherit from and be attached to main. If you create a branch while on another branch of yours, the created branch will inherit from and be attached to that branch: you have a branch of a branch.

Usually, you want to create a branch off of main, so make sure your current branch is main. If its not, switch to it as described in the section above.

**Note that** you should usually pull from the origin remote (the git repository) before branching. This is because you probably want to branch off the most recent version of main (or whichever branch you're branching from). Its possible that there are commits that have been pushed to the git repository that haven't been pulled to your machine yet, and you're working off an outdated version of your branch. **For more details** (or if you run into trouble pulling from origin), see [Remotes](remotes.md).

Follow the instructions below for your workflow (Terminal or VS Code) to create a branch. 

### Terminal
Make sure you're on the correct branch, then pull to make sure you're up to date:
```bash
git pull
```

Then, create a new branch with:

```bash
git switch -c <new branch name>
```

Note that this is the same command for switching branches. The `-c` flag will create a new branch, and then switch to it.

### VS Code
To check if you're on the branch you want to be on, look in the bottom left corner. The below screenshot shows that you're currently on the main branch.

![VS Code screenshot showing how to check your branch](../res/img/VS-Code-Branch-Check.png)

Make sure your branch is up to date by pressing the **pull** button in the source control panel.

![VS Code screenshot showing how to pull from main](../res/img/VS-Code-Pull-Main.png)

You can now create your branch by pressing the branch button in the bottom left, selecting create branch, inputting a name, and pressing enter.
![VS Code screenshot showing how to create a branch](../res/img/VS-Code-Create-Branch.png)
![VS Code screenshot showing a new branch being named](../res/img/VS-Code-Branch-Naming.png)

## Merging Branches
WIP

## Deleting Branches
WIP
