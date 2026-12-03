# Nature exemplar: gotham omics figure

Source composer: `~/KundishoraLab/brain-avm/gotham/scripts/07_manuscript_figures/_composites/assemble.py`
with the panel producers `Fig3/render_fig3b_volcano.py`, `Fig2/render_fig2c_paired_boxes.py` and the
plotting idioms in `_helpers/_nam.py`. The heatmap follows `~/ELab/Faeron/vendor/biome-lib/panels.R`
(`panel_heatmap`).

What it shows: the Nature-family omics look.
- a: a volcano with magenta and blue significant points, dotted threshold lines, and the top labels
  stacked in a column at each side with dotted leaders.
- b: a clustered heatmap with white tile borders and a blue-neutral-magenta scale.
- c: filled thin boxes with every observation shown.
- d: a 100% composition whose classes are joined between bars by translucent bands.

The figure is 183 mm wide and 130 mm tall, with 7 pt Arial text, 6 pt ticks and bold lower-case tags.

    .venv/bin/python figlib/exemplars/nature__gotham/figure.py   # -> figure_py.pdf / .png
    Rscript figlib/exemplars/nature__gotham/figure.R              # -> figure_r.pdf / .png

The data are figlib's synthetic demo data (`diffexp.csv`, `continuous.csv`, `ordinal.csv`). None of the
paper's genes, specimens or results are used.
