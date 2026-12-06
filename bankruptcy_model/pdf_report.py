#PDF analysis report for frozen one-year model predictions.
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape
import json
import math
import os

ROOT = Path(__file__).resolve().parents[1]

def generate_analysis_pdf(companies, predictions, pipeline, output_path):
    import numpy as np
    os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".dev_artifacts/matplotlib_cache"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.pagesizes import A4
    import textwrap

    if companies["company_id"].tolist()!=predictions["company_id"].tolist():
        raise ValueError("Company identifiers do not align with predictions.")
    features=pipeline["features"]
    contribution_cols=["contrib_"+f for f in features]
    scores=predictions[contribution_cols].sum(axis=1)+predictions["contrib_baseline"]
    if not np.allclose(scores,predictions["score"],atol=1e-5):
        raise ValueError("Feature contributions do not sum to model scores.")
    if not np.allclose(1/(1+np.exp(-scores)),predictions["probability"],atol=1e-6):
        raise ValueError("Model probabilities and explanations disagree.")

    fontdir=Path(matplotlib.get_data_path())/"fonts/ttf"

    pdfmetrics.registerFont(TTFont("ReportSans",str(fontdir/"DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("ReportSansBold",str(fontdir/"DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFontFamily("ReportSans",normal="ReportSans",bold="ReportSansBold")
    navy="#12283B";teal="#137D87";red="#BD4C42";grey="#546474"
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="TitleCustom",fontName="ReportSansBold",fontSize=25,leading=30,textColor=colors.HexColor(navy),spaceAfter=14))
    styles.add(ParagraphStyle(name="SectionCustom",fontName="ReportSansBold",fontSize=14,leading=18,textColor=colors.HexColor(navy),spaceBefore=12,spaceAfter=8))
    styles.add(ParagraphStyle(name="BodyCustom",fontName="ReportSans",fontSize=9,leading=14,textColor=colors.HexColor(navy),spaceAfter=8))
    styles.add(ParagraphStyle(name="SmallCustom",parent=styles["BodyCustom"]))
    styles.add(ParagraphStyle(name="TableCustom",fontName="ReportSans",fontSize=7.5,leading=11,textColor=colors.HexColor(navy),spaceAfter=6))
    registry=json.loads((ROOT/"config/features.json").read_text())
    labels={f["source_column"]:f["definition"] for f in registry["features"]}

    # attr aded
    labels.update({"Attr10":"Equity / total assets","Attr14":"(Gross profit + interest) / total assets",
      "Attr15":"365 * liabilities / (gross profit + depreciation)","Attr17":"Total assets / liabilities",
      "Attr18":"Gross profit / total assets","Attr27":"Operating profit / financial expenses",
      "Attr37":"(Current assets - inventory) / long-term liabilities",
      "Attr43":"Receivables and inventory turnover days",
      "Attr48":"Operating profit less depreciation / assets (source definition)",
      "Attr49":"Operating profit less depreciation / sales (source definition)",
      "Attr52":"365 * short-term liabilities / cost of products sold",
      "Attr55":"Working capital","Attr60":"Sales / inventory","Attr63":"Sales / short-term liabilities"})


    def para(text,style="BodyCustom"):
        return Paragraph(escape(str(text)),styles[style])

    def table(rows,widths):
        t=Table([[para(v,"TableCustom") for v in row] for row in rows],colWidths=widths,repeatRows=1)
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#E3EDF2")),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F4F7F9")]),
            ("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),8),
            ("RIGHTPADDING",(0,0),(-1,-1),8),("TOPPADDING",(0,0),(-1,-1),5),
            ("BOTTOMPADDING",(0,0),(-1,-1),3)]))
        return t
    def chart(fig,width=499,height=230):
        b=BytesIO();fig.savefig(b,format="png",dpi=180,facecolor="white");plt.close(fig);b.seek(0)
        return Image(b,width=width,height=height)
    def decorate(c,doc):
        w,h=A4;c.saveState();c.setFillColor(colors.HexColor(navy));c.rect(0,h-12,w,12,fill=1,stroke=0)
        c.setFont("ReportSans",8);c.setFillColor(colors.HexColor(grey))
        c.drawString(48,28,"COMPANY BANKRUPTCY RISK  |  ONE-YEAR ANALYSIS")
        c.drawRightString(w-48,28,str(doc.page));c.restoreState()
    output_path.parent.mkdir(parents=True,exist_ok=True)
    doc=SimpleDocTemplate(str(output_path),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=48,
                         title="Company Bankruptcy Risk - Analysis",author="",
                         subject="One-year company risk predictions and feature contributions")
    story=[para("Company bankruptcy risk","TitleCustom"),

           para("This report estimates each company's probability of bankruptcy within one year after its financial observation. "
                "The model combines 64 financial indicators covering profitability, debt, liquidity and operating activity. "
                "The results support an early assessment of financial distress and show which indicators influence each estimate."),
           para(f"{len(companies)} company profiles analyzed. Warning threshold: {pipeline['threshold']:.2%}. "
                "A warning is issued when the model probability meets or exceeds this threshold.")]
    rows=[["Company","Risk","Warning","Observed outcome"]]
    for _,r in predictions.iterrows():
        rows.append([r.company_name,f"{r.probability:.2%}","YES" if r.predicted_class else "NO",
                     {"0":"No bankruptcy","1":"Bankruptcy","":"Unknown"}[str(r.observed_bankruptcy)]])
    story += [table(rows,[218,65,65,151]),Spacer(1,12)]
    fig,ax=plt.subplots(figsize=(8.3,3.7));fig.subplots_adjust(left=.35,right=.91,bottom=.17,top=.96)
    probs=predictions.probability.to_numpy()*100
    ax.barh(range(len(probs)),probs,color=[red if v else teal for v in predictions.predicted_class],height=.55)
    ax.set_yticks(range(len(probs)),predictions.company_name,fontsize=8)
    ax.invert_yaxis();ax.set_xlim(0,105);ax.set_xticks([0,25,50,75,100]);ax.set_xlabel("Estimated bankruptcy probability (%)",fontsize=9)
    ax.axvline(pipeline["threshold"]*100,color=navy,linestyle="--",linewidth=1)
    for i,v in enumerate(probs):ax.text(v+1,i,f"{v:.1f}%",va="center",fontsize=8)
    ax.spines[["top","right"]].set_visible(False)
    story += [chart(fig,height=175),
       para("Understanding the comparison","SectionCustom"),
       para("Each bar shows a company's estimated probability of bankruptcy over the following year. "
            "Its length follows the 0-100% scale, and the percentage at its end gives the estimate. "
            "Longer bars indicate higher estimated risk."),
       para(f"The dashed line marks the {pipeline['threshold']:.2%} warning threshold. Red bars reach or exceed this line "
            "and trigger a warning; teal bars remain below it. The threshold was selected on validation data "
            "to balance detecting bankruptcies with limiting false alarms, so a warning can occur below 50%."),
       para("The estimates reflect patterns learned from historical financial records. The following pages explain "
            "which indicators contribute most to each result. The observed outcome records what happened after the "
            "financial observation, allowing the prediction to be compared with the historical result."),
       para("Every estimate carries uncertainty, and bankruptcy can occur even below the warning threshold. "
            "These examples illustrate individual predictions; overall performance is evaluated on the full test set."),
       para("The model uses the UCI Polish Companies Bankruptcy dataset, which provides forecast horizons from one to five years. "
            "This report uses the case with a one-year outcome. Dataset reference: DOI 10.24432/C5F600, licensed under CC BY 4.0.")]
    for i,(_,r) in enumerate(predictions.iterrows()):
        raw=companies.iloc[i]
        warning_text = ("This estimate reaches the warning threshold, so the model flags the company for attention."
                        if r.predicted_class else
                        "This estimate is below the warning threshold, so the model issues no warning.")
        story += [PageBreak(),para(r.company_name,"TitleCustom"),
                  para(f"The model estimates a {r.probability:.2%} probability of bankruptcy over the following year. " + warning_text),
                  table([["Estimated risk","Warning","Observed outcome"],
                         [f"{r.probability:.2%}","YES" if r.predicted_class else "NO",
                          {"0":"No bankruptcy","1":"Bankruptcy","":"Unknown"}[str(r.observed_bankruptcy)]]],[166,166,167]),
                  para("What influences this estimate","SectionCustom"),
                  para("The chart shows the eight indicators with the largest contributions to this company's prediction. "
                       "Red bars raise the model score and teal bars lower it. Longer bars represent a stronger influence.")]
        values=np.array([float(r[c]) for c in contribution_cols])
        idx=np.argsort(-np.abs(values),kind="stable")[:8]
        keys=[features[j] for j in idx];top=values[idx]
        fig,ax=plt.subplots(figsize=(8.3,4.2));fig.subplots_adjust(left=.52,right=.95,bottom=.15,top=.97)
        names=[textwrap.fill(labels[k],43) for k in keys]
        ax.barh(range(8),top,color=[red if v>0 else teal for v in top],height=.58)
        ax.set_yticks(range(8),names,fontsize=7);ax.invert_yaxis()
        ax.axvline(0,color=navy,linewidth=.8);ax.set_xlabel("SHAP contribution to model score (log-odds)",fontsize=8)
        ax.spines[["top","right"]].set_visible(False)
        story += [chart(fig,height=220),para("Contributions are expressed in log-odds, the score scale used by the model. "
                   "The model combines these contributions with its baseline and converts the total into a probability. "
                   "The table pairs each indicator's observed financial value with its contribution.")]
        rows=[["Indicator","Observed value","Contribution"]]
        for k,v in zip(keys,top):
            value=raw[k]
            rows.append([labels[k],"Missing" if math.isnan(value) else f"{value:.6g}",f"{v:+.4f}"])
        story += [table(rows,[299,100,100])]
        remainder=float(values.sum()-top.sum());baseline=float(r.contrib_baseline)
        story += [Spacer(1,8),
                   para("The remaining 56 indicators also contribute to the final estimate. "
                        "The CSV results include every contribution for a complete numerical explanation."),
                   para(("All 64 financial indicators were supplied, and their values fall within the ranges observed in training."
                         if not r.warnings else
                         "Some inputs require attention: " + str(r.warnings) + ". "
                         "The model uses learned missing-value paths where an input is blank."))]
    doc.build(story,onFirstPage=decorate,onLaterPages=decorate)
    return output_path

def run_report(companies_path,model_dir,output,overwrite=False):
    from .inference import analyze
    protected=[companies_path,model_dir/"model.json",model_dir/"pipeline.json",model_dir/"report.json"]
    if output.suffix.lower()!=".pdf":
        raise ValueError("PDF output path must end in .pdf.")
    if output.resolve() in [p.resolve() for p in protected]:
        raise ValueError("Output must not overwrite input data or model artifacts.")
    if output.exists() and not overwrite:
        raise ValueError("PDF already exists; use --overwrite or choose another --output.")
    companies,results,pipeline=analyze(companies_path,model_dir)
    generate_analysis_pdf(companies,results,pipeline,output)
    print(f"Saved PDF report for {len(companies)} companies: {output}")
    return 0
