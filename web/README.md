# The website

[`index.html`](../index.html) at the top of the repository links to a page in each day's folder. Each page is that day's `teach.sh`, step by step, with its wiring pictures. It works the same way as [pihut-advent](https://github.com/abuxton/pihut-advent/tree/main/web)'s, and has the same look.

**Don't edit the pages by hand.** They're made from the lessons, so change `teach.sh` or a README, then:

```bash
make site                       # write the pages
python3 web/build.py --check    # are they up to date?
```

`make test` checks that too, along with every link and picture. A new day gets its page once it has a `teach.sh` and a `README.md`.

To see the pages, run `python3 -m http.server` at the top of the repository and open <http://localhost:8000>.

| File | What it's for |
|---|---|
| `build.py` | Makes the pages. `ON_THE_PAGE` in it holds the few words that differ from the terminal |
| `lesson.js`, `lesson.css` | Next and Back, and the layout |
| `style.css` | A copy of the [dojo](https://github.com/abuxton/dojo)'s stylesheet |

The steps that push this repository to GitHub are left out.

## Putting them online

GitHub Pages serves the repository as it is, from `main` and `/ (root)`, with no build. The empty `.nojekyll` file tells GitHub not to process anything.
