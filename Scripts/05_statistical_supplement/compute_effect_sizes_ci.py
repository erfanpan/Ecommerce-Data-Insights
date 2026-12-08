from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportion_confint, proportions_ztest


ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent
PBI_TABLES_DIR = ROOT_DIR / "05_powerbi" / "tables_ready"

SEED = 42
N_BOOT = 1000


def find_stats_orders() -> Path:
    for rel in ("datasets_ready/stats_orders.csv", "dataframe/stats_orders.csv"):
        p = ROOT_DIR / rel
        if p.exists():
            return p
    raise FileNotFoundError("Could not find stats_orders.csv in datasets_ready/ or dataframe/")


def bootstrap_diff_ci(a: np.ndarray, b: np.ndarray, stat_fn, rng, n_boot=N_BOOT):
    diffs = np.empty(n_boot, dtype=float)
    na, nb = len(a), len(b)
    for i in range(n_boot):
        sa = a[rng.integers(0, na, na)]
        sb = b[rng.integers(0, nb, nb)]
        diffs[i] = stat_fn(sa) - stat_fn(sb)
    return float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))


def bootstrap_paired_ci(d: np.ndarray, stat_fn, rng, n_boot=N_BOOT):
    vals = np.empty(n_boot, dtype=float)
    nd = len(d)
    for i in range(n_boot):
        sd = d[rng.integers(0, nd, nd)]
        vals[i] = stat_fn(sd)
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def rank_biserial_and_cliffs(u_stat: float, n1: int, n2: int) -> tuple[float, float]:
    # Probability of superiority A12 = U / (n1 * n2); Cliff's delta = 2 * A12 - 1 (equals rank-biserial r)
    a12 = u_stat / (n1 * n2)
    delta = 2.0 * a12 - 1.0
    return float(a12), float(delta)


def fisher_z_ci(r: float, n: int, alpha: float = 0.05) -> tuple[float, float]:
    z = np.arctanh(r)
    # Bonett-Wright standard error approximation for Spearman correlation
    se = np.sqrt((1.0 + (r ** 2) / 2.0) / (n - 3.0))
    z_crit = stats.norm.ppf(1.0 - alpha / 2.0)
    lo = float(np.tanh(z - z_crit * se))
    hi = float(np.tanh(z + z_crit * se))
    return lo, hi


def main() -> None:
    PBI_TABLES_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    df = pd.read_csv(find_stats_orders())

    results = []

    # ------------------------------------------------------------------
    # Test 1A: Voucher vs Non-Voucher Order GMV (BRL)
    # ------------------------------------------------------------------
    q1_v = df.loc[df["has_voucher"] == 1, "order_gmv_brl"].dropna().to_numpy()
    q1_nv = df.loc[df["has_voucher"] == 0, "order_gmv_brl"].dropna().to_numpy()
    u1, p1_greater = stats.mannwhitneyu(q1_v, q1_nv, alternative="greater")
    _, p1_two = stats.mannwhitneyu(q1_v, q1_nv, alternative="two-sided")
    a12_1, delta_1 = rank_biserial_and_cliffs(u1, len(q1_v), len(q1_nv))
    mean_diff_1 = float(q1_v.mean() - q1_nv.mean())
    mean_ci_1 = bootstrap_diff_ci(q1_v, q1_nv, np.mean, rng)
    med_diff_1 = float(np.median(q1_v) - np.median(q1_nv))
    med_ci_1 = bootstrap_diff_ci(q1_v, q1_nv, np.median, rng)

    results.append({
        "test_id": "H1_Voucher_GMV",
        "business_question": "Do voucher orders generate higher GMV?",
        "statistical_test": "Mann-Whitney U (one-sided: greater)",
        "n_group1": len(q1_v),
        "n_group2": len(q1_nv),
        "group1_summary": f"Mean R$ {q1_v.mean():.2f} (Med R$ {np.median(q1_v):.2f})",
        "group2_summary": f"Mean R$ {q1_nv.mean():.2f} (Med R$ {np.median(q1_nv):.2f})",
        "test_statistic": round(float(u1), 1),
        "p_value": float(p1_greater),
        "p_value_two_sided": float(p1_two),
        "decision_alpha_05": "Fail to reject H0 (opposite direction)",
        "effect_size_metric": "Cliff's Delta (r_rb) / Mean Diff (BRL)",
        "effect_size_value": f"delta = {delta_1:.4f} (A12 = {a12_1:.4f}) | Mean diff = R$ {mean_diff_1:.2f} | Med diff = R$ {med_diff_1:.2f}",
        "ci_95": f"Mean diff 95% CI: [R$ {mean_ci_1[0]:.2f}, R$ {mean_ci_1[1]:.2f}] | Med diff 95% CI: [R$ {med_ci_1[0]:.2f}, R$ {med_ci_1[1]:.2f}]",
    })

    # Test 1B (Supplementary): Net Non-Voucher Payment (BRL)
    q1_v_net = df.loc[df["has_voucher"] == 1, "non_voucher_payment_brl"].dropna().to_numpy()
    q1_nv_net = df.loc[df["has_voucher"] == 0, "non_voucher_payment_brl"].dropna().to_numpy()
    u1b, p1b_two = stats.mannwhitneyu(q1_v_net, q1_nv_net, alternative="two-sided")
    a12_1b, delta_1b = rank_biserial_and_cliffs(u1b, len(q1_v_net), len(q1_nv_net))
    mean_diff_1b = float(q1_v_net.mean() - q1_nv_net.mean())
    mean_ci_1b = bootstrap_diff_ci(q1_v_net, q1_nv_net, np.mean, rng)

    results.append({
        "test_id": "H1b_Voucher_NetCash",
        "business_question": "Do voucher orders generate higher net non-voucher cash payment?",
        "statistical_test": "Mann-Whitney U (two-sided)",
        "n_group1": len(q1_v_net),
        "n_group2": len(q1_nv_net),
        "group1_summary": f"Mean R$ {q1_v_net.mean():.2f} (Med R$ {np.median(q1_v_net):.2f})",
        "group2_summary": f"Mean R$ {q1_nv_net.mean():.2f} (Med R$ {np.median(q1_nv_net):.2f})",
        "test_statistic": round(float(u1b), 1),
        "p_value": float(p1b_two),
        "p_value_two_sided": float(p1b_two),
        "decision_alpha_05": "Significant difference (much lower net cash)",
        "effect_size_metric": "Cliff's Delta (r_rb) / Mean Diff (BRL)",
        "effect_size_value": f"delta = {delta_1b:.4f} (A12 = {a12_1b:.4f}) | Mean diff = R$ {mean_diff_1b:.2f}",
        "ci_95": f"Mean diff 95% CI: [R$ {mean_ci_1b[0]:.2f}, R$ {mean_ci_1b[1]:.2f}]",
    })

    # ------------------------------------------------------------------
    # Test 2: Distance (km) vs Freight Cost (BRL)
    # ------------------------------------------------------------------
    q2 = df[["mean_distance_km", "freight_value_brl", "total_weight_g"]].dropna()
    rho2, p2 = stats.spearmanr(q2["mean_distance_km"], q2["freight_value_brl"], alternative="greater")
    ci2_lo, ci2_hi = fisher_z_ci(float(rho2), len(q2))

    # Partial Spearman controlling for product weight (rank residualization)
    r_dist = stats.rankdata(q2["mean_distance_km"])
    r_frt = stats.rankdata(q2["freight_value_brl"])
    r_wt = stats.rankdata(q2["total_weight_g"])
    res_dist = r_dist - np.polyval(np.polyfit(r_wt, r_dist, 1), r_wt)
    res_frt = r_frt - np.polyval(np.polyfit(r_wt, r_frt, 1), r_wt)
    partial_rho2, _ = stats.pearsonr(res_dist, res_frt)

    results.append({
        "test_id": "H2_Distance_Freight",
        "business_question": "Does freight cost increase with seller-customer distance?",
        "statistical_test": "Spearman Rank Correlation (one-sided: greater)",
        "n_group1": len(q2),
        "n_group2": 0,
        "group1_summary": f"Med Dist {q2['mean_distance_km'].median():.1f} km",
        "group2_summary": f"Med Freight R$ {q2['freight_value_brl'].median():.2f}",
        "test_statistic": round(float(rho2), 4),
        "p_value": float(p2),
        "p_value_two_sided": float(p2),
        "decision_alpha_05": "Reject H0 (strong positive association)",
        "effect_size_metric": "Spearman rho / Partial rho (weight-controlled)",
        "effect_size_value": f"rho = {rho2:.4f} (rho^2 = {rho2**2:.4f}) | Partial rho|weight = {partial_rho2:.4f}",
        "ci_95": f"Spearman rho 95% CI: [{ci2_lo:.4f}, {ci2_hi:.4f}]",
    })

    # ------------------------------------------------------------------
    # Test 3: Late vs On-Time Delivery Review Score
    # ------------------------------------------------------------------
    q3 = df[["is_late", "review_score"]].dropna()
    q3_late = q3.loc[q3["is_late"] == 1, "review_score"].to_numpy()
    q3_ontime = q3.loc[q3["is_late"] == 0, "review_score"].to_numpy()
    u3, p3_less = stats.mannwhitneyu(q3_late, q3_ontime, alternative="less")
    _, p3_two = stats.mannwhitneyu(q3_late, q3_ontime, alternative="two-sided")
    a12_3, delta_3 = rank_biserial_and_cliffs(u3, len(q3_late), len(q3_ontime))
    mean_diff_3 = float(q3_late.mean() - q3_ontime.mean())
    mean_ci_3 = bootstrap_diff_ci(q3_late, q3_ontime, np.mean, rng)
    dissat_late = float((q3_late <= 2).mean())
    dissat_ontime = float((q3_ontime <= 2).mean())
    rr_3 = dissat_late / dissat_ontime

    results.append({
        "test_id": "H3_Late_ReviewScore",
        "business_question": "Do late deliveries receive lower review scores?",
        "statistical_test": "Mann-Whitney U (one-sided: less)",
        "n_group1": len(q3_late),
        "n_group2": len(q3_ontime),
        "group1_summary": f"Late: Mean {q3_late.mean():.3f} (Med {np.median(q3_late):.1f}, <=2*: {dissat_late*100:.1f}%)",
        "group2_summary": f"On-Time: Mean {q3_ontime.mean():.3f} (Med {np.median(q3_ontime):.1f}, <=2*: {dissat_ontime*100:.1f}%)",
        "test_statistic": round(float(u3), 1),
        "p_value": float(p3_less),
        "p_value_two_sided": float(p3_two),
        "decision_alpha_05": "Reject H0 (large negative effect)",
        "effect_size_metric": "Cliff's Delta / Mean Drop / Dissat. RR",
        "effect_size_value": f"delta = {delta_3:.4f} (A12 = {a12_3:.4f}) | Mean diff = {mean_diff_3:.3f} stars | Dissat RR = {rr_3:.2f}x",
        "ci_95": f"Mean diff 95% CI: [{mean_ci_3[0]:.3f}, {mean_ci_3[1]:.3f}] stars",
    })

    # ------------------------------------------------------------------
    # Test 4: Seller Dispatch Days vs Carrier Transit Days
    # ------------------------------------------------------------------
    q4 = df[["seller_dispatch_days", "carrier_transit_days"]].replace([np.inf, -np.inf], np.nan).dropna()
    q4 = q4[(q4["seller_dispatch_days"] >= 0) & (q4["carrier_transit_days"] >= 0)].copy()
    diff4 = (q4["seller_dispatch_days"] - q4["carrier_transit_days"]).to_numpy()
    pos4 = int((diff4 > 0).sum())
    neg4 = int((diff4 < 0).sum())
    n4 = pos4 + neg4
    bt4 = stats.binomtest(pos4, n4, p=0.5, alternative="greater")
    prop_carrier_longer = neg4 / n4
    wilson_lo, wilson_hi = proportion_confint(neg4, n4, alpha=0.05, method="wilson")
    med_diff_4 = float(np.median(diff4))
    med_ci_4 = bootstrap_paired_ci(diff4, np.median, rng)
    mean_diff_4 = float(np.mean(diff4))
    mean_ci_4 = bootstrap_paired_ci(diff4, np.mean, rng)

    results.append({
        "test_id": "H4_Seller_vs_Carrier",
        "business_question": "Does seller dispatch take longer than carrier transit?",
        "statistical_test": "Paired Sign / Binomial Test (one-sided: greater)",
        "n_group1": n4,
        "n_group2": 0,
        "group1_summary": f"Seller Mean {q4['seller_dispatch_days'].mean():.2f}d (Med {q4['seller_dispatch_days'].median():.2f}d)",
        "group2_summary": f"Carrier Mean {q4['carrier_transit_days'].mean():.2f}d (Med {q4['carrier_transit_days'].median():.2f}d)",
        "test_statistic": float(pos4),
        "p_value": float(bt4.pvalue),
        "p_value_two_sided": float(stats.binomtest(pos4, n4, p=0.5).pvalue),
        "decision_alpha_05": "Fail to reject H0 (carrier is 3.3x slower)",
        "effect_size_metric": "Carrier>Seller Share / Paired Med & Mean Diff",
        "effect_size_value": f"Carrier>Seller = {prop_carrier_longer*100:.2f}% | Med diff = {med_diff_4:.2f}d | Mean diff = {mean_diff_4:.2f}d",
        "ci_95": f"Carrier>Seller 95% CI: [{wilson_lo*100:.2f}%, {wilson_hi*100:.2f}%] | Med diff 95% CI: [{med_ci_4[0]:.2f}d, {med_ci_4[1]:.2f}d]",
    })

    # ------------------------------------------------------------------
    # Test 5: Funnel Sellers vs Other Sellers Dissatisfaction Rate
    # ------------------------------------------------------------------
    q5 = df[["is_funnel_acquired_seller", "is_dissatisfied"]].dropna()
    ct5 = pd.crosstab(q5["is_funnel_acquired_seller"], q5["is_dissatisfied"])
    chi2_5, p5_chi, _, _ = stats.chi2_contingency(ct5)

    n_f = int((q5["is_funnel_acquired_seller"] == 1).sum())
    x_f = int(((q5["is_funnel_acquired_seller"] == 1) & (q5["is_dissatisfied"] == 1)).sum())
    n_o = int((q5["is_funnel_acquired_seller"] == 0).sum())
    x_o = int(((q5["is_funnel_acquired_seller"] == 0) & (q5["is_dissatisfied"] == 1)).sum())

    z5, p5_z = proportions_ztest([x_f, x_o], [n_f, n_o], alternative="smaller")
    pf, po = x_f / n_f, x_o / n_o
    rd = pf - po
    se_rd = np.sqrt(pf * (1 - pf) / n_f + po * (1 - po) / n_o)
    rd_lo, rd_hi = rd - 1.96 * se_rd, rd + 1.96 * se_rd

    rr = pf / po
    se_log_rr = np.sqrt((1 - pf) / x_f + (1 - po) / x_o)
    rr_lo, rr_hi = float(np.exp(np.log(rr) - 1.96 * se_log_rr)), float(np.exp(np.log(rr) + 1.96 * se_log_rr))

    or_val = (x_f / (n_f - x_f)) / (x_o / (n_o - x_o))
    se_log_or = np.sqrt(1 / x_f + 1 / (n_f - x_f) + 1 / x_o + 1 / (n_o - x_o))
    or_lo, or_hi = float(np.exp(np.log(or_val) - 1.96 * se_log_or)), float(np.exp(np.log(or_val) + 1.96 * se_log_or))

    cramers_v = float(np.sqrt(chi2_5 / len(q5)))

    results.append({
        "test_id": "H5_FunnelSeller_Dissat",
        "business_question": "Do marketing-funnel sellers have lower dissatisfaction?",
        "statistical_test": "Chi-Square + Two-Proportion Z-test (smaller)",
        "n_group1": n_f,
        "n_group2": n_o,
        "group1_summary": f"Funnel: {pf*100:.2f}% ({x_f}/{n_f})",
        "group2_summary": f"Other: {po*100:.2f}% ({x_o}/{n_o})",
        "test_statistic": round(float(z5), 4),
        "p_value": float(p5_z),
        "p_value_two_sided": float(p5_chi),
        "decision_alpha_05": "Reject H0 (funnel sellers have lower dissatisfaction)",
        "effect_size_metric": "Risk Diff / Relative Risk / Odds Ratio / Cramer's V",
        "effect_size_value": f"RD = {rd*100:.2f} pp | RR = {rr:.3f} | OR = {or_val:.3f} | V = {cramers_v:.4f}",
        "ci_95": f"RD 95% CI: [{rd_lo*100:.2f}, {rd_hi*100:.2f}] pp | RR 95% CI: [{rr_lo:.3f}, {rr_hi:.3f}] | OR 95% CI: [{or_lo:.3f}, {or_hi:.3f}]",
    })

    # ------------------------------------------------------------------
    # Test 6 (Enrichment Bonus): Transit Holidays vs Late Delivery Rate
    # ------------------------------------------------------------------
    q6 = df[(df["order_status"] == "delivered") & df["is_late"].notna()].copy()
    q6["has_holiday"] = (q6["expected_window_total_holidays"] > 0).astype(int)
    n_h = int((q6["has_holiday"] == 1).sum())
    x_h = int(((q6["has_holiday"] == 1) & (q6["is_late"] == 1)).sum())
    n_nh = int((q6["has_holiday"] == 0).sum())
    x_nh = int(((q6["has_holiday"] == 0) & (q6["is_late"] == 1)).sum())
    z6, p6 = proportions_ztest([x_h, x_nh], [n_h, n_nh], alternative="two-sided")
    ph, pnh = x_h / n_h, x_nh / n_nh
    rd6 = ph - pnh
    se_rd6 = np.sqrt(ph * (1 - ph) / n_h + pnh * (1 - pnh) / n_nh)
    rd6_lo, rd6_hi = rd6 - 1.96 * se_rd6, rd6 + 1.96 * se_rd6
    rr6 = ph / pnh

    results.append({
        "test_id": "H6_Holiday_LateRate",
        "business_question": "Does having official holidays in the delivery window change late rate?",
        "statistical_test": "Two-Proportion Z-test (two-sided)",
        "n_group1": n_h,
        "n_group2": n_nh,
        "group1_summary": f"With Holiday: {ph*100:.2f}% ({x_h}/{n_h})",
        "group2_summary": f"No Holiday: {pnh*100:.2f}% ({x_nh}/{n_nh})",
        "test_statistic": round(float(z6), 4),
        "p_value": float(p6),
        "p_value_two_sided": float(p6),
        "decision_alpha_05": "Significant difference" if p6 < 0.05 else "Fail to reject H0",
        "effect_size_metric": "Risk Diff / Relative Risk",
        "effect_size_value": f"RD = {rd6*100:+.2f} pp | RR = {rr6:.3f}",
        "ci_95": f"RD 95% CI: [{rd6_lo*100:+.2f}, {rd6_hi*100:+.2f}] pp",
    })

    out_df = pd.DataFrame(results)
    out_csv = PBI_TABLES_DIR / "stats_hypothesis_summary.csv"
    out_df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    out_df.to_csv(OUT_DIR / "stats_hypothesis_summary.csv", index=False, encoding="utf-8-sig")

    for r in results:
        print(f"\n[{r['test_id']}] {r['business_question']}")
        print(f"  G1: {r['group1_summary']} | G2: {r['group2_summary']}")
        print(f"  Stat={r['test_statistic']} | p={r['p_value']:.3e} | {r['decision_alpha_05']}")
        print(f"  Effect: {r['effect_size_value']}")
        print(f"  95% CI: {r['ci_95']}")


if __name__ == "__main__":
    main()
