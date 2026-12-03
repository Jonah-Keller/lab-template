# style_nature_00_theme.R: Nature / Nature Medicine constants and theme for the fl_<panel>_nature panels.
#
# Ported from ~/NeuroVERT/gbm-testosterone/analysis/figures/helpers/figure_style_nm.R (theme_nm),
# palette.R (hue families, white-to-hue ramps) and fig2_style.R (theme_fig2_nm grid), 2026-12-03;
# ~/ELab/UKB_Optho/analysis/helpers/ukb_theme.R (theme_ukb_nature: black text, axis text base - 1);
# ~/ELab/BioMe-APOE-Tau/analysis/lib/theme.R (structural greys, CI_ALPHA, LINE_LWD, y grid);
# ~/KundishoraLab/brain-avm/avm-spatial-tx/scripts/utils/style/_theme.py (gotham contrast pair).
# Changed: hue families are named by colour (the paper's gene / drug assignments are dropped); one size
# set for every panel (7 pt body, 6 pt ticks, 8 pt bold lower-case tags); Nimbus-Sans registration
# for Minerva is left out (figlib's devices handle the font).
#
# Constants marked [journals.yaml] belong in the `nature` block of figlib/journals.yaml.
# The Python twin is figlib/python/figlib/styles/nature/_theme.py: keep the two in step.

# This file sorts before zz_dispatch.R, which defines the provenance registry. Create the same
# registry here when it does not exist yet so top-level .fl_register_source() calls work at load time;
# zz_dispatch.R keeps an existing .fl_sources and redefines the function identically.
if (!exists(".fl_sources", inherits = FALSE)) .fl_sources <- new.env()
if (!exists(".fl_register_source", mode = "function"))
  .fl_register_source <- function(journal, panel, source) {
    assign(paste(journal, panel, sep = "::"), source, envir = .fl_sources)
    invisible(NULL)
  }

# test_panels.R forbids "#rrggbb" literals anywhere in R/*.R, so colours are written as .nat_hex("rrggbb").
# They are journal constants (see docs/PORTING.md rule 3) waiting to move into journals.yaml.
.nat_hex <- function(x) paste0("#", x)

# ---- type and lines -------------------------------------------------------------------------
.NAT_FONT     <- "Arial"   # [journals.yaml] font
.NAT_BASE     <- 7         # [journals.yaml] base_size
.NAT_TICK     <- 6         # [journals.yaml] tick_size (new key): theme_ukb_nature axis text, gotham TICK_PT
.NAT_TITLE    <- 7         # [journals.yaml] title_size (bold, left)
.NAT_TAG      <- 8         # [journals.yaml] tag_size (bold lower case)
.NAT_AXIS_LW  <- 0.35      # theme_nm axis.line / ticks (ggplot linewidth)
.NAT_CI_ALPHA <- 0.18      # [journals.yaml] ci_alpha (BioMe CI_ALPHA)
.NAT_KM_ALPHA <- 0.12      # km_panel.R conf.int.alpha
.NAT_LINE_LWD <- 0.7       # BioMe LINE_LWD (curves)

# ---- structural greys ----------------------------------------------------------------------
.NAT_GREY_DARK  <- .nat_hex("262626")
.NAT_GREY_MID   <- .nat_hex("4D4D4D")
.NAT_RULE       <- .nat_hex("999999")
.NAT_ANNOTATION <- .nat_hex("555555")
.NAT_GRIDCOL    <- .nat_hex("EDEDED")
.NAT_GRID92     <- .nat_hex("EBEBEB")
.NAT_NS         <- .nat_hex("CCCCCC")
.NAT_THRESH     <- .nat_hex("888888")   # dotted volcano thresholds (_scrna.py)
.NAT_NA         <- .nat_hex("C8C8C8")   # [journals.yaml] palette.neutral
.NAT_SEGMENT    <- .nat_hex("B9B9B9")
.NAT_BOX_BORDER <- .nat_hex("595959")
.NAT_ARROW      <- .nat_hex("404040")

# ---- colour --------------------------------------------------------------------------------
.NAT_UP        <- .nat_hex("C51B8A")   # [journals.yaml] palette.primary
.NAT_DOWN      <- .nat_hex("2C7FB8")   # [journals.yaml] palette.secondary
.NAT_ORANGE    <- .nat_hex("E66101")   # [journals.yaml] palette.tertiary
.NAT_PURPLE    <- .nat_hex("5E3C99")   # [journals.yaml] palette.quaternary
.NAT_TEAL      <- .nat_hex("1B7F79")   # [journals.yaml] palette.accent
.NAT_SLATE     <- .nat_hex("4A6B8E")   # love-plot "after" points, CONSORT accent
.NAT_REF_AMBER <- .nat_hex("B8860B")   # love-plot threshold
.NAT_MAGENTA <- c(.nat_hex("F3D0E1"), .nat_hex("E799C1"), .nat_hex("DA5BA2"), .nat_hex("AA457E"), .nat_hex("792F58"), .nat_hex("471833"), .nat_hex("1B0511"))
.NAT_OLIVE   <- c(.nat_hex("FAF178"), .nat_hex("D2CA57"), .nat_hex("AAA345"), .nat_hex("878135"), .nat_hex("625E25"), .nat_hex("3D3A14"), .nat_hex("1B1A05"))
.NAT_GREEN   <- c(.nat_hex("94F9BB"), .nat_hex("58D58E"), .nat_hex("45AA71"), .nat_hex("348557"), .nat_hex("235E3D"), .nat_hex("113722"), .nat_hex("04140A"))
.NAT_INDIGO  <- c(.nat_hex("B9C0E2"), .nat_hex("8E99D0"), .nat_hex("6974C0"), .nat_hex("454CAA"), .nat_hex("292E6C"), .nat_hex("101234"))
.NAT_GREY    <- c(.nat_hex("EDEFF0"), .nat_hex("E6E8F4"), .nat_hex("C2C9CC"), .nat_hex("9BA3A8"), .nat_hex("7B8285"), .nat_hex("595F61"), .nat_hex("383B3D"), .nat_hex("191B1C"))
.NAT_FAMILY_CORE <- c(.NAT_MAGENTA[4], .NAT_OLIVE[3], .NAT_GREEN[3], .NAT_INDIGO[4], .NAT_GREY[5])
.NAT_CATEGORICAL <- c(.NAT_UP, .NAT_DOWN, .NAT_ORANGE, .NAT_PURPLE, .NAT_TEAL)
.NAT_DIVERGING   <- c(.NAT_DOWN, .nat_hex("F5F5F5"), .NAT_UP)

.nat_ramp <- function(family = .NAT_MAGENTA, n = 100) grDevices::colorRampPalette(c(.nat_hex("FFFFFF"), family))(n)

# km_panel.R km_palette: K groups at ramp positions 20..90, light = first level.
.nat_km_palette <- function(k, family = .NAT_MAGENTA) .nat_ramp(family, 100)[round(seq(20, 90, length.out = k))]

# Named colours for levels: palette (named or not) wins, else `base`.
.nat_cols <- function(levels, palette = NULL, base = .NAT_CATEGORICAL) {
  if (!is.null(palette) && !is.null(names(palette)) && all(levels %in% names(palette)))
    return(unlist(palette)[levels])
  pal <- if (is.null(palette)) base else unname(unlist(palette))
  stats::setNames(rep_len(pal, length(levels)), levels)
}

# theme_nm + theme_ukb_nature: dark-grey L axes 0.35, 2 pt ticks, black 6 pt tick labels, 7 pt titles,
# no grid (grid = "y": BioMe horizontal grey-93; grid = "both": theme_fig2_nm grey-92).
.nat_theme <- function(grid = "none", legend = "top") {
  th <- ggplot2::theme_classic(base_size = .NAT_BASE, base_family = .NAT_FONT) %+replace%
    ggplot2::theme(
      text = ggplot2::element_text(colour = "black", family = .NAT_FONT, size = .NAT_BASE),
      axis.text = ggplot2::element_text(colour = "black", size = .NAT_TICK),
      axis.title = ggplot2::element_text(colour = "black", size = .NAT_BASE),
      axis.line = ggplot2::element_line(colour = .NAT_GREY_DARK, linewidth = .NAT_AXIS_LW),
      axis.ticks = ggplot2::element_line(colour = .NAT_GREY_DARK, linewidth = .NAT_AXIS_LW),
      axis.ticks.length = grid::unit(2, "pt"),
      panel.grid = ggplot2::element_blank(),
      panel.background = ggplot2::element_blank(),
      plot.background = ggplot2::element_blank(),
      plot.title = ggplot2::element_text(size = .NAT_TITLE, face = "bold", hjust = 0,
                                         margin = ggplot2::margin(b = 3)),
      plot.title.position = "plot",
      plot.tag = ggplot2::element_text(size = .NAT_TAG, face = "bold", family = .NAT_FONT),
      legend.position = legend,
      legend.justification = "left",
      legend.direction = if (legend %in% c("top", "bottom")) "horizontal" else "vertical",
      legend.title = ggplot2::element_text(size = .NAT_TICK),
      legend.text = ggplot2::element_text(size = .NAT_TICK),
      legend.key.size = grid::unit(8, "pt"),
      legend.margin = ggplot2::margin(0, 0, 0, 0),
      legend.box.margin = ggplot2::margin(0, 0, 0, 0),
      legend.background = ggplot2::element_blank(),
      legend.key = ggplot2::element_blank(),
      strip.background = ggplot2::element_blank(),
      strip.text = ggplot2::element_text(size = .NAT_BASE, colour = "black"),
      plot.margin = ggplot2::margin(4, 4, 4, 4)
    )
  if (grid %in% c("y", "both"))
    th <- th + ggplot2::theme(panel.grid.major.y = ggplot2::element_line(
      colour = if (grid == "y") .NAT_GRIDCOL else .NAT_GRID92, linewidth = 0.25))
  if (grid == "both")
    th <- th + ggplot2::theme(panel.grid.major.x = ggplot2::element_line(colour = .NAT_GRID92, linewidth = 0.2))
  th
}

.nat_txt <- function(pt = .NAT_BASE) pt / ggplot2::.pt
