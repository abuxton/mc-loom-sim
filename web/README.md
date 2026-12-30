# The website

[`index.html`](../index.html) at the top of the repository links to a page in each day's folder. Each page is that day's `teach.sh`, step by step, beside a [simulated Mega](player/README.md) wired to that day's bench. **My own Mega** at the top swaps to the wiring pictures and commands for the real one. It has the same layout as [pihut-advent](https://github.com/abuxton/pihut-advent/tree/main/web)'s Let it Glow pages.

**Don't edit the pages by hand.** They're made from the lessons, so change `teach.sh` or a README, then:

```bash
make site                       # write the pages
python3 web/build.py --check    # are they up to date?
```

`make test` checks that too, along with every link and picture, and says if a sketch needs compiling again. A new day gets its page once it has a `teach.sh` and a `README.md`. [`player/README.md`](player/README.md#change-it) says what its simulator needs.

To see the pages, run `python3 -m http.server` at the top of the repository and open <http://localhost:8000>.

| File | What it's for |
|---|---|
| `build.py` | Makes the pages. `ON_THE_PAGE` in it holds the few words that differ from the terminal |
| `simulator.py` | What each step says and does in the simulator, where that differs from the bench |
| `bench.py` | Makes each day's bench for the simulator, in `bench/`, from `tools/breadboard.py` |
| `sketches.py` | Compiles the sketches the simulator runs |
| `player/` | The simulated Mega. It has its own licence, the AGPL |
| `lesson.js`, `lesson.css` | Next and Back, the Run buttons, and the layout |
| `theme/` | The blog's look, copied from dojo |
| `lessons.json` | The date and banner on each lesson's card |

The steps that push this repository to GitHub are left out.

## The blog's look

The sidebar, breadcrumb, fonts and colours are [the blog](https://blog.abcdevelopment.co.uk)'s. They live in `theme/`, a copy of the kit in [dojo](https://github.com/abuxton/dojo/tree/main/common/teach/assets), so **don't edit `theme/` here**. Change it in dojo, then:

```bash
python3 web/theme/blog_theme.py update                    # from dojo's main branch
python3 web/theme/blog_theme.py update --from ../dojo     # or from a clone beside this one
make site
```

`lesson.css` holds only what these pages add. Use the variables at the top of `theme/style.css` in it, not colours or fonts of its own, so the pages follow the blog in light and dark.

`lessons.json` has the month and the banner on each lesson's card. A new lesson gets its line when you build: the month it was first committed, and `live`. Change the status by hand to `draft` or `archived`.

## Putting them online

GitHub Pages serves the repository as it is, from `main` and `/ (root)`, with no build. The empty `.nojekyll` file tells GitHub not to process anything.
