"""ROC and calibration panels. First written for JNS (ported from the ASCEND paper, see
figlib/styles/jns/_prediction.py); until another journal needs its own look, the JNS version is also
the shared layout. Imported lazily to avoid a circular import with figlib.styles.
"""


def roc(data, outcome="outcome", score="score", group=None, ci=False, labels=None, digits=3, **kwargs):
    """ROC curves with AUC in the legend (DeLong CI with ci=True). score: one column or a list."""
    from ..styles.jns._prediction import roc as _roc
    return _roc(data, outcome=outcome, score=score, group=group, ci=ci, labels=labels, digits=digits, **kwargs)


def calibration(data, outcome="outcome", prob="prob", group=None, bins=10, smooth=True, hist=True, **kwargs):
    """Calibration plot: binned observed vs predicted, optional LOESS and a histogram strip."""
    from ..styles.jns._prediction import calibration as _cal
    return _cal(data, outcome=outcome, prob=prob, group=group, bins=bins, smooth=smooth, hist=hist, **kwargs)
