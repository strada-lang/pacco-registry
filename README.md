# pacco-registry

The packages that `pacco`, the package manager of
[Strada](https://strada-lang.org), knows by name. Browse them at
[strada-lang.org/packages.html](https://strada-lang.org/packages.html).

```sh
pacco search json
pacco add NAME
```

This repository holds no code, only one small file per version:
`packages/NAME/VERSION.toml`, with the package's repository, the exact commit
and a checksum of its files. `pacco` installs nothing that differs from them.

## Listing your package

1. Put your modules in `lib/`, tests in `t/`, and add a `README` and a
   `LICENSE` file.
2. `pacco init` writes a `pacco.toml`; fill in the description and the license.
3. `pacco check` compiles the modules and runs the tests.
4. Commit, push to GitHub and run `pacco publish`. It tags the commit and opens
   a page on GitHub that proposes the new file here. Do not write the file by
   hand: the check compares it with your repository.

A person looks at every new package. After that, new versions from an owner of
the package are merged by themselves once the check passes, unless something
needs a look: other owners, new modules, C code for the first time.

`owners` in `pacco.toml` lists the GitHub logins that may publish; without it,
that is the owner of the repository. A package that belongs to an organization
needs the line.

## Rules

- A published version never changes. A bad one can be withdrawn: add a line
  `yanked = "REASON"` above `[dependencies]` in its file. Nobody gets it anew,
  and projects that have it locked keep working.
- A module belongs to one package, and no module may have the name of one that
  comes with Strada.
- A listed package needs only listed packages.
- No compiled files, no links, no misleading names.

## What listing means

The check verifies that the file describes the repository truthfully, that the
modules compile and that the tests pass. For a new package somebody looked at
what it is. **It does not mean that the code is safe or good.** Read what you
depend on, and report a harmful package with an issue here.

## For reviewers

The check's summary has a line `REVIEW` for everything worth a look. Look at
the repository: is it what it says, is the name fair, does the C code (if any)
do what it should?

## The index

The website reads one file with the newest version of every package:
[`index.json`](https://github.com/strada-lang/pacco-registry/blob/index/index.json),
on the branch `index`. The workflow `.github/workflows/index.yml` writes it
with `.github/scripts/index.py` after every change to `main` and once a day.
It replaces the branch each time, so do not edit the file there: change
`packages/`. `pacco` itself does not use the index.
