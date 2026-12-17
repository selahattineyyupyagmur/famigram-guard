"""Markdown tables and the t-interval over three seeds."""
import numpy as np

T3 = 4.303                                               # Student t, 2 degrees of freedom, 95%


def md(df, index, fmt="{:.3f}"):
    head = "| " + " | ".join([index] + [str(c) for c in df.columns]) + " |\n" + "|---" * (len(df.columns) + 1) + "|\n"
    return head + "".join("| " + " | ".join([str(i)] + [x if isinstance(x, str) else fmt.format(x) for x in r]) + " |\n"
                          for i, r in zip(df.index, df.to_numpy()))


def ci(x):
    x = np.asarray(x, float)
    return f"{x.mean():+.3f} [{x.mean() - T3 * x.std(ddof=1) / 3 ** .5:+.3f}, {x.mean() + T3 * x.std(ddof=1) / 3 ** .5:+.3f}]"
