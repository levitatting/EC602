# EC602

## EC602 final project submission

Copy the block below into the course submission page. [Final project branch](https://github.com/levitatting/EC602/tree/ec602-final-23-33) · [Demo video](https://drive.google.com/file/d/1pTd_OEcG0lqNBTT4nOgEkCsX-JT2J2Cx/view?usp=sharing) · [Live GitHub test](https://github.com/levitatting/EC602/tree/ec602-final-23-33#optional-live-github-upload-and-download)

```text
Thread-to-Skill · EC602 Track 1 · Yiyang Hong and Zhenyu Shi

Final branch (Issues #23 and #33)
https://github.com/levitatting/EC602/tree/ec602-final-23-33

Final report
https://github.com/levitatting/EC602/blob/ec602-final-23-33/REPORT.md

Demo video
https://drive.google.com/file/d/1pTd_OEcG0lqNBTT4nOgEkCsX-JT2J2Cx/view?usp=sharing

Run these commands in Bash or zsh on macOS with Git and uv installed.
git clone --branch ec602-final-23-33 --single-branch https://github.com/levitatting/EC602.git thread-to-skill-ec602
cd thread-to-skill-ec602
uv sync
uv run python -m unittest discover -s tests -v
uv run python examples/demo_stats.py
bash presentation_demo/run_demo.sh check --after "$(pwd -P)"

All 90 automated tests passed. The offline rehearsal passed its before-and-after checks.
A separate live GitHub test uploaded a synthetic skill bundle to a private test repository and downloaded it into a fresh workspace. The imported SKILL.md matched the GitHub copy byte for byte and validated with zero errors.

Optional live GitHub test commands
https://github.com/levitatting/EC602/tree/ec602-final-23-33#optional-live-github-upload-and-download
```
