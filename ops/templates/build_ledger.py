# 事務台帳（Excel / Googleスプレッドシート対応）を生成する
import sys, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter as L

OUT = sys.argv[1]
FREE = len(sys.argv) > 2 and sys.argv[2] == "free"
YEAR = 2026
NAVY, NAVY_D, NAVY_L, NAVY_M = "1D3A6E", "132A52", "EEF3FB", "C7D4EA"
SHU, SHU_L = "E8553D", "FDEEEA"
INK, LINE, BG = "1F2937", "E3E8EF", "F6F8FB"
FONT = "游ゴシック"
thin = Side(style="thin", color=LINE)
B = Border(left=thin, right=thin, top=thin, bottom=thin)
F = lambda **k: Font(name=FONT, color=k.pop("color", INK), **k)
fill = lambda c: PatternFill("solid", fgColor=c)
INPUT = fill("FFFFFF"); CALC = fill(BG)
YEN = '#,##0;[Red]-#,##0;"-"'
DATE = "yyyy/mm/dd"
N = 300  # 台帳の行数

wb = Workbook()

def title(ws, text, sub, width):
    ws.sheet_view.showGridLines = False
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=width)
    ws["A1"] = text; ws["A1"].font = F(size=16, bold=True, color="FFFFFF")
    ws["A1"].fill = fill(NAVY); ws["A1"].alignment = Alignment(vertical="center", indent=1)
    ws.row_dimensions[1].height = 34
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=width)
    ws["A2"] = sub; ws["A2"].font = F(size=10, color="4B5563")
    ws["A2"].alignment = Alignment(vertical="center", indent=1, wrap_text=True)
    ws.row_dimensions[2].height = 30

def header(ws, row, cols, widths):
    for i, (h, w) in enumerate(zip(cols, widths), 1):
        c = ws.cell(row=row, column=i, value=h)
        c.font = F(bold=True, color="FFFFFF", size=10); c.fill = fill(NAVY_D)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); c.border = B
        ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[row].height = 32

def body(ws, r1, r2, ncol, calc_cols, fmts):
    for r in range(r1, r2 + 1):
        for c in range(1, ncol + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = B; cell.font = F(size=10)
            cell.fill = CALC if c in calc_cols else INPUT
            if c in fmts: cell.number_format = fmts[c]
            cell.alignment = Alignment(vertical="center")

# ---------- はじめに ----------
ws = wb.active; ws.title = "はじめに"
ws.sheet_view.showGridLines = False
ws.column_dimensions["A"].width = 3; ws.column_dimensions["B"].width = 22; ws.column_dimensions["C"].width = 74
ws.merge_cells("B2:C2"); ws["B2"] = "ひとり事業の事務台帳"
ws["B2"].font = F(size=22, bold=True, color=NAVY); ws.row_dimensions[2].height = 40
ws.merge_cells("B3:C3"); ws["B3"] = "請求・入金・経費・月次の数字を、1つのファイルで。（Excel／Googleスプレッドシート対応）"
ws["B3"].font = F(size=11, color="4B5563")
ws["B4"].fill = fill(SHU); ws["C4"].fill = fill(SHU); ws.row_dimensions[4].height = 4
rows = [
    ("使い方", None),
    ("1. 設定", "「設定」シートで、年度（西暦）と屋号・お名前を入れます。年度を変えると月次集計の12か月が切り替わります。"),
    ("2. 取引先", "「取引先」シートに、取引先ごとの支払条件（何か月後の何日払いか）と源泉徴収の有無を入れます。"),
    ("3. 請求台帳", "請求書を出したら1行追加します。白いセルだけ入力すれば、消費税・源泉徴収税・請求額・支払期日・入金状況は自動で出ます。仕事を終えた日と発行日が違うときは、右端の「納品日」も入れます。"),
    ("4. 入金の記録", "入金があったら「入金日」と「入金額」を入れます。期日を過ぎた未入金は赤、入金済みは灰色になります。"),
    ("5. 経費帳", "経費を払ったら1行追加します。カード払いの日付は、引き落とし日ではなく利用した日です。勘定科目は一覧から選べます（迷ったら「勘定科目の目安」シート）。"),
    ("6. 月次集計", "売上・経費・差引・未入金が月ごとに自動で集計され、グラフになります。確定申告の準備にも使えます。"),
    ("7. 取引先別", "取引先ごとの請求件数・売上・未入金が1年分まとまります。"),
    ("8. 入金予定", "支払期日の月ごとに、入金予定・入金済・未入金が出ます。期日を過ぎた未入金の合計と件数、今月と来月の入金予定も一目で分かります。"),
    ("9. 決算書の転記", "確定申告の準備用。1年分の売上・源泉徴収税・経費を、青色申告決算書・収支内訳書の科目の並びでまとめます。"),
    ("色の意味", None),
    ("白いセル", "入力するところです。"),
    ("灰色のセル", "計算式が入っています。上書きしないでください（消してしまったら、上の行をコピーすると戻ります）。"),
    ("計算のきまり", None),
    ("消費税", "税率ごとに、税抜金額×税率の1円未満を切り捨てています（10%と8%の欄を分けています）。"),
    ("源泉徴収税", "税抜金額が100万円以下は10.21%、100万円を超える部分は20.42%（1円未満切り捨て）。消費税を請求書で分けて書いている場合の計算です。"),
    ("売上の年と月", "請求台帳の「納品日」で集計します（空欄なら発行日）。12月に納品して1月に請求書を出した分は、納品日に12月の日付を入れると、納品した年の売上になります。"),
] + ([] if FREE else [
    ("経費の年と月", "経費帳の「日付」で集計します。12月に受け取った品物や終わった作業の代金を1月に払う場合は、原則として12月の経費なので、日付は12月にします。先に払っていて受け取りが翌年になる分は、受け取った日の日付にします。"),
]) + [
    ("支払期日", "発行日を締め日とみなし、取引先の「支払月」「支払日」から計算します。支払日に31と入れると月末になります。土日祝の調整はしていません。"),
    ("請求番号", "発行日の年月＋その月の連番（例：202612-001）を自動で付けます。手入力で上書きしてもかまいません。"),
    ("年度の切り替え", None),
    ("同じファイルで続ける", "「設定」の年度を新しい年に変えるだけで、月次集計・取引先別・入金予定が新しい年に切り替わります。前の年の行は消さなくても集計に混ざりません（台帳は300行まで）。"),
    ("年ごとに分ける", "① ファイルを複製して名前に年を入れる（例：事務台帳_2027）② 新しいファイルの年度を変える ③ 請求台帳は入金済みの行だけ削除し、未入金の行は残す（入金予定に出続けます）④ 経費帳の前の年の行を削除。取引先はそのまま使えます。12月に納品して1月に請求した分と、12月に受け取って1月に払った経費は、前の年のファイルに入れてください。"),
    ("前の年のファイル", "確定申告が終わるまでは消さずに保管してください。月次集計の「年間合計」が申告の準備に使えます。"),
    ("ご注意", None),
    ("", "サンプルの行（「サンプル」と書いた取引先と、その請求・経費）は、確認が済んだら行ごと削除してください。"),
    ("", "計算結果は目安です。税務の判断が必要なときは、国税庁の案内や税理士などの専門家にご確認ください。"),
    ("", "Googleスプレッドシートで使うときは、Googleドライブにアップロードして「Googleスプレッドシートで開く」を選んでください。"),
]
r = 6
for k, v in rows:
    if v is None:
        r += 1
        ws.cell(row=r, column=2, value=k).font = F(size=12, bold=True, color=NAVY)
        ws.cell(row=r, column=2).border = Border(bottom=Side(style="medium", color=NAVY_M))
        ws.cell(row=r, column=3).border = Border(bottom=Side(style="medium", color=NAVY_M))
    else:
        ws.cell(row=r, column=2, value=k).font = F(size=10, bold=True)
        c = ws.cell(row=r, column=3, value=v); c.font = F(size=10); c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(row=r, column=2).alignment = Alignment(vertical="top")
        ws.row_dimensions[r].height = 14 * -(-len(v) // 38) + 6 if len(v) > 120 else 46 if len(v) > 80 else 30 if len(v) > 40 else 18
        if k == "灰色のセル": ws.cell(row=r, column=2).fill = CALC
    r += 1

# ---------- 設定 ----------
s = wb.create_sheet("設定"); title(s, "設定", "年度と事業者の情報を入れます。", 3)
s.column_dimensions["A"].width = 26; s.column_dimensions["B"].width = 34; s.column_dimensions["C"].width = 40
items = [("年度（西暦）", YEAR, "例：2026。月次集計の1月〜12月がこの年になります。"),
         ("屋号・お名前", "（ここに屋号またはお名前）", ""),
         ("インボイス登録番号", "", "T＋13桁。未登録なら空欄のまま。"),
         ("請求番号の頭につける文字", "", "例：INV-（空欄なら年月＋連番だけ）")]
for i, (k, v, note) in enumerate(items, 4):
    s.cell(row=i, column=1, value=k).font = F(bold=True, size=10)
    c = s.cell(row=i, column=2, value=v); c.font = F(size=11); c.border = B; c.fill = INPUT
    s.cell(row=i, column=3, value=note).font = F(size=9, color="6B7280")
    s.row_dimensions[i].height = 22
YEAR_REF = "設定!$B$4"; PREFIX_REF = "設定!$B$7"

# ---------- 取引先 ----------
t = wb.create_sheet("取引先")
title(t, "取引先", "支払月：0＝当月、1＝翌月、2＝翌々月。支払日：1〜30の日付、または31（＝月末）。源泉徴収：個人に払ってもらう報酬で、源泉徴収される取引なら「あり」。", 5)
header(t, 4, ["取引先名", "支払月", "支払日", "源泉徴収", "メモ"], [30, 10, 10, 12, 40])
body(t, 5, 104, 5, set(), {})
for r, row in enumerate([("株式会社サンプル商事", 1, 31, "なし", "月末締め翌月末払い（サンプル）"),
                         ("サンプル出版", 2, 10, "あり", "月末締め翌々月10日払い（サンプル）"),
                         ("合同会社サンプル", 0, 31, "なし", "当月末払い（サンプル）")], 5):
    for c, v in enumerate(row, 1): t.cell(row=r, column=c, value=v)
dv = DataValidation(type="list", formula1='"あり,なし"', allow_blank=True); t.add_data_validation(dv); dv.add("D5:D104")
dv = DataValidation(type="whole", operator="between", formula1="0", formula2="12", allow_blank=True); t.add_data_validation(dv); dv.add("B5:B104")
dv = DataValidation(type="whole", operator="between", formula1="1", formula2="31", allow_blank=True); t.add_data_validation(dv); dv.add("C5:C104")
t.freeze_panes = "A5"
CL = "取引先!$A$5:$D$104"

# ---------- 請求台帳 ----------
w = wb.create_sheet("請求台帳")
title(w, "請求台帳", "白いセル（発行日・取引先・件名・税抜金額・入金日・入金額・納品日）だけ入力します。灰色のセルは自動計算です。納品日が発行日と同じなら空欄でかまいません。", 16)
cols = ["請求番号", "発行日", "取引先", "件名", "税抜金額\n(10%)", "税抜金額\n(8%)", "消費税", "源泉徴収税",
        "請求額\n(振込予定額)", "支払期日", "入金日", "入金額", "差額\n(未入金)", "状態", "納品日\n(完了日)", "売上の日\n(集計用)"]
header(w, 4, cols, [13, 12, 24, 32, 13, 12, 11, 12, 14, 12, 12, 13, 12, 10, 12, 12])
calc = {1, 7, 8, 9, 10, 13, 14, 16}
body(w, 5, 4 + N, 16, calc, {15: DATE, 16: DATE, 2: DATE, 5: YEN, 6: YEN, 7: YEN, 8: YEN, 9: YEN, 10: DATE, 11: DATE, 12: YEN, 13: YEN})
for r in range(5, 5 + N):
    f = lambda s_: s_.replace("{r}", str(r))
    w[f"A{r}"] = f('=IF(B{r}="","",{P}&TEXT(B{r},"yyyymm")&"-"&TEXT(COUNTIFS($B$5:B{r},">="&DATE(YEAR(B{r}),MONTH(B{r}),1),$B$5:B{r},"<"&DATE(YEAR(B{r}),MONTH(B{r})+1,1)),"000"))').replace("{P}", PREFIX_REF)
    w[f"G{r}"] = f('=IF(B{r}="","",ROUNDDOWN(N(E{r})*0.1,0)+ROUNDDOWN(N(F{r})*0.08,0))')
    w[f"H{r}"] = f('=IF(B{r}="","",IF(IFERROR(VLOOKUP(C{r},' + CL + ',4,FALSE),"なし")="あり",IF(N(E{r})+N(F{r})<=1000000,ROUNDDOWN((N(E{r})+N(F{r}))*0.1021,0),ROUNDDOWN((N(E{r})+N(F{r})-1000000)*0.2042,0)+102100),0))')
    w[f"I{r}"] = f('=IF(B{r}="","",N(E{r})+N(F{r})+G{r}-H{r})')
    w[f"J{r}"] = f('=IF(OR(B{r}="",C{r}=""),"",IFERROR(IF(VLOOKUP(C{r},' + CL + ',3,FALSE)>=31,EOMONTH(B{r},VLOOKUP(C{r},' + CL + ',2,FALSE)),MIN(DATE(YEAR(B{r}),MONTH(B{r})+VLOOKUP(C{r},' + CL + ',2,FALSE),VLOOKUP(C{r},' + CL + ',3,FALSE)),EOMONTH(B{r},VLOOKUP(C{r},' + CL + ',2,FALSE)))),""))')
    w[f"M{r}"] = f('=IF(B{r}="","",I{r}-N(L{r}))')
    w[f"N{r}"] = f('=IF(B{r}="","",IF(M{r}<=0,"入金済",IF(N(L{r})>0,"一部入金",IF(AND(J{r}<>"",TODAY()>J{r}),"期日超過","未入金"))))')
    w[f"P{r}"] = f('=IF(B{r}="","",IF(O{r}="",B{r},O{r}))')
    for c in "AGHIJMNP": w[f"{c}{r}"].alignment = Alignment(horizontal="center" if c in "ANJP" else "right", vertical="center")
samples = [(dt.date(YEAR, 10, 31), "株式会社サンプル商事", "10月分 サイト更新作業（サンプル）", 150000, None, dt.date(YEAR, 11, 30), 165000),
           (dt.date(YEAR, 11, 30), "株式会社サンプル商事", "11月分 サイト更新作業（サンプル）", 150000, None, None, None),
           (dt.date(YEAR, 11, 30), "サンプル出版", "原稿料 12本（サンプル）", 96000, None, None, None),
           (dt.date(YEAR, 12, 15), "合同会社サンプル", "撮影と画像加工（サンプル）", 80000, 5000, None, None)]
for i, (d, cl, ttl, a10, a8, pd, pa) in enumerate(samples, 5):
    w[f"B{i}"], w[f"C{i}"], w[f"D{i}"], w[f"E{i}"] = d, cl, ttl, a10
    if a8: w[f"F{i}"] = a8
    if i < 8: w[f"O{i}"] = d  # 最後の1件は空欄（発行日で集計される例）
    if pd: w[f"K{i}"], w[f"L{i}"] = pd, pa
dv = DataValidation(type="list", formula1="=取引先!$A$5:$A$104", allow_blank=True); w.add_data_validation(dv); dv.add(f"C5:C{4+N}")
rng = f"A5:P{4+N}"
w.conditional_formatting.add(rng, FormulaRule(formula=['$N5="期日超過"'], fill=fill(SHU_L), font=Font(color="C8402B", bold=True)))
w.conditional_formatting.add(rng, FormulaRule(formula=['$N5="入金済"'], font=Font(color="9CA3AF")))
w.freeze_panes = "C5"; w.auto_filter.ref = f"A4:P{4+N}"

# ---------- 経費帳 ----------
CATS = ["旅費交通費", "通信費", "消耗品費", "接待交際費", "会議費", "広告宣伝費", "支払手数料", "外注費", "地代家賃", "水道光熱費",
        "新聞図書費", "研修費", "租税公課", "損害保険料", "修繕費", "荷造運賃", "減価償却費", "雑費"]
e = wb.create_sheet("経費帳")
title(e, "経費帳", "日付は支払った日（カードは利用した日。12月に受け取って1月に払う分は12月の日付）。家事と兼用の費用は、事業で使った割合の金額を入れてください。", 7)
header(e, 4, ["日付", "支払先", "勘定科目", "内容", "金額（税込）", "支払方法", "インボイス"], [12, 24, 14, 34, 14, 12, 12])
body(e, 5, 4 + N, 7, set(), {1: DATE, 5: YEN})
for i, row in enumerate([(dt.date(YEAR, 12, 1), "サンプル通信", "通信費", "インターネット回線 12月分（サンプル）", 5280, "口座振替", "あり"),
                         (dt.date(YEAR, 12, 3), "サンプル電鉄", "旅費交通費", "打ち合わせ 往復（サンプル）", 840, "電子マネー", "あり"),
                         (dt.date(YEAR, 12, 8), "サンプル書店", "新聞図書費", "業務用の参考書（サンプル）", 2970, "カード", "あり")], 5):
    for c, v in enumerate(row, 1): e.cell(row=i, column=c, value=v)
lists = wb.create_sheet("リスト")  # 選択肢（非表示）
for i, c in enumerate(CATS, 1): lists.cell(row=i, column=1, value=c)
for i, c in enumerate(["現金", "カード", "振込", "口座振替", "電子マネー", "その他"], 1): lists.cell(row=i, column=2, value=c)
lists.sheet_state = "hidden"
dv = DataValidation(type="list", formula1=f"=リスト!$A$1:$A${len(CATS)}", allow_blank=True); e.add_data_validation(dv); dv.add(f"C5:C{4+N}")
dv = DataValidation(type="list", formula1="=リスト!$B$1:$B$6", allow_blank=True); e.add_data_validation(dv); dv.add(f"F5:F{4+N}")
dv = DataValidation(type="list", formula1='"あり,なし"', allow_blank=True); e.add_data_validation(dv); dv.add(f"G5:G{4+N}")
e.freeze_panes = "B5"; e.auto_filter.ref = f"A4:G{4+N}"

# ---------- 月次集計 ----------
m = wb.create_sheet("月次集計")
title(m, "月次集計", "「設定」の年度の1月〜12月を自動で集計します（売上は納品日、経費は経費帳の日付で計上。納品日が空欄なら発行日）。入力は不要です。", 8)
header(m, 4, ["月", "売上（税抜）", "消費税", "源泉徴収税", "経費（税込）", "差引\n（売上−経費）", "入金額", "未入金"], [10, 15, 13, 13, 15, 16, 15, 14])
body(m, 5, 17, 8, set(range(1, 9)), {k: YEN for k in range(2, 9)})
R = f"請求台帳!$P$5:$P${4+N}"; ER = f"経費帳!$A$5:$A${4+N}"
for i in range(12):
    r = 5 + i; mo = i + 1
    st = f"DATE({YEAR_REF},{mo},1)"; en = f"DATE({YEAR_REF},{mo + 1},1)"
    cond = f'{R},">="&{st},{R},"<"&{en}'
    m[f"A{r}"] = f"{mo}月"
    m[f"B{r}"] = f"=SUMIFS(請求台帳!$E$5:$E${4+N},{cond})+SUMIFS(請求台帳!$F$5:$F${4+N},{cond})"
    m[f"C{r}"] = f"=SUMIFS(請求台帳!$G$5:$G${4+N},{cond})"
    m[f"D{r}"] = f"=SUMIFS(請求台帳!$H$5:$H${4+N},{cond})"
    m[f"E{r}"] = f'=SUMIFS(経費帳!$E$5:$E${4+N},{ER},">="&{st},{ER},"<"&{en})'
    m[f"F{r}"] = f"=B{r}-E{r}"
    m[f"G{r}"] = f"=SUMIFS(請求台帳!$L$5:$L${4+N},{cond})"
    m[f"H{r}"] = f"=SUMIFS(請求台帳!$M$5:$M${4+N},{cond})"
m["A17"] = "年間合計"
for c in "BCDEFGH": m[f"{c}17"] = f"=SUM({c}5:{c}16)"
for c in range(1, 9):
    m.cell(row=17, column=c).font = F(bold=True, size=10); m.cell(row=17, column=c).fill = fill(NAVY_L)
    m.cell(row=17, column=c).border = Border(top=Side(style="medium", color=NAVY), bottom=thin, left=thin, right=thin)
# 勘定科目別
m["J4"] = "勘定科目"; m["K4"] = "年間の経費"
for c in ("J4", "K4"):
    m[c].font = F(bold=True, color="FFFFFF", size=10); m[c].fill = fill(NAVY_D); m[c].border = B
    m[c].alignment = Alignment(horizontal="center", vertical="center")
m.column_dimensions["I"].width = 3; m.column_dimensions["J"].width = 16; m.column_dimensions["K"].width = 14
for i, cat in enumerate(CATS, 5):
    m[f"J{i}"] = cat
    m[f"K{i}"] = f'=SUMIFS(経費帳!$E$5:$E${4+N},経費帳!$C$5:$C${4+N},J{i},{ER},">="&DATE({YEAR_REF},1,1),{ER},"<"&DATE({YEAR_REF}+1,1,1))'
    for c in ("J", "K"):
        m[f"{c}{i}"].border = B; m[f"{c}{i}"].font = F(size=10); m[f"{c}{i}"].fill = CALC
    m[f"K{i}"].number_format = YEN
ch = BarChart(); ch.type = "col"; ch.title = "月別の売上と経費"; ch.style = 10
ch.add_data(Reference(m, min_col=2, min_row=4, max_row=16), titles_from_data=True)
ch.add_data(Reference(m, min_col=5, min_row=4, max_row=16), titles_from_data=True)
ch.set_categories(Reference(m, min_col=1, min_row=5, max_row=16))
ch.series[0].graphicalProperties.solidFill = NAVY; ch.series[1].graphicalProperties.solidFill = SHU
ch.height, ch.width = 8, 22; ch.y_axis.numFmt = "#,##0"; ch.y_axis.majorGridlines = None
m.add_chart(ch, "A20")
m.freeze_panes = "B5"

# ---------- 取引先別 ----------
c = wb.create_sheet("取引先別")
title(c, "取引先別", "「設定」の年度の、取引先ごとの売上と未入金です（納品日で集計。空欄なら発行日）。取引先シートに入れた順に並びます。入力は不要です。", 5)
header(c, 4, ["取引先", "請求件数", "売上（税抜）", "請求額の合計", "未入金"], [30, 10, 16, 16, 16])
body(c, 5, 104, 5, set(range(1, 6)), {3: YEN, 4: YEN, 5: YEN})
for i in range(100):
    r = 5 + i; src = f"取引先!$A${r}"
    yr = f'{R},">="&DATE({YEAR_REF},1,1),{R},"<"&DATE({YEAR_REF}+1,1,1)'
    cc = f'請求台帳!$C$5:$C${4+N},$A{r}'
    c[f"A{r}"] = f'=IF({src}="","",{src})'
    c[f"B{r}"] = f'=IF(A{r}="","",COUNTIFS({cc},{yr}))'
    c[f"C{r}"] = f'=IF(A{r}="","",SUMIFS(請求台帳!$E$5:$E${4+N},{cc},{yr})+SUMIFS(請求台帳!$F$5:$F${4+N},{cc},{yr}))'
    c[f"D{r}"] = f'=IF(A{r}="","",SUMIFS(請求台帳!$I$5:$I${4+N},{cc},{yr}))'
    c[f"E{r}"] = f'=IF(A{r}="","",SUMIFS(請求台帳!$M$5:$M${4+N},{cc},{yr}))'
c.freeze_panes = "A5"

# ---------- 入金予定 ----------
p = wb.create_sheet("入金予定")
title(p, "入金予定", "請求台帳の支払期日をもとに、月ごとの入金予定と未入金をまとめます。年度の1月から翌年3月まで（年末の請求の入金も見えるように）。入力は不要です。", 6)
DUE = f"請求台帳!$J$5:$J${4+N}"; ST = f"請求台帳!$N$5:$N${4+N}"
kpi = [("期日を過ぎた未入金", f'=SUMIFS(請求台帳!$M$5:$M${4+N},{ST},"期日超過")+SUMIFS(請求台帳!$M$5:$M${4+N},{ST},"一部入金",{DUE},"<"&TODAY())', YEN),
       ("そのうちの件数", f'=COUNTIFS({ST},"期日超過")+COUNTIFS({ST},"一部入金",{DUE},"<"&TODAY())', '0"件"'),
       ("今月の入金予定（未入金）", f'=SUMIFS(請求台帳!$M$5:$M${4+N},{DUE},">="&DATE(YEAR(TODAY()),MONTH(TODAY()),1),{DUE},"<"&DATE(YEAR(TODAY()),MONTH(TODAY())+1,1))', YEN),
       ("来月の入金予定（未入金）", f'=SUMIFS(請求台帳!$M$5:$M${4+N},{DUE},">="&DATE(YEAR(TODAY()),MONTH(TODAY())+1,1),{DUE},"<"&DATE(YEAR(TODAY()),MONTH(TODAY())+2,1))', YEN)]
for i, (k, fm, nf) in enumerate(kpi):
    r = 4 + i
    p.cell(row=r, column=1, value=k).font = F(bold=True, size=10)
    p.cell(row=r, column=1).fill = fill(NAVY_L); p.cell(row=r, column=1).border = B
    p.cell(row=r, column=1).alignment = Alignment(vertical="center", indent=1)
    p.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    v = p.cell(row=r, column=2, value=fm); v.number_format = nf; v.border = B; v.fill = CALC
    v.font = F(size=12, bold=True, color=SHU if i < 2 else NAVY); v.alignment = Alignment(horizontal="right", vertical="center")
    p.cell(row=r, column=3).border = B
    p.row_dimensions[r].height = 24
HR = 9
header(p, HR, ["支払期日の月", "入金予定額\n（請求額）", "入金済", "未入金", "うち期日超過", "請求件数"], [24, 16, 16, 16, 16, 10])
body(p, HR + 1, HR + 15, 6, set(range(1, 7)), {2: YEN, 3: YEN, 4: YEN, 5: YEN, 6: '0"件"'})
for i in range(15):
    r = HR + 1 + i
    st = f"DATE({YEAR_REF},{i + 1},1)"; en = f"DATE({YEAR_REF},{i + 2},1)"
    cond = f'{DUE},">="&{st},{DUE},"<"&{en}'
    p[f"A{r}"] = f"={st}"; p[f"A{r}"].number_format = 'yyyy"年"m"月"'
    p[f"A{r}"].alignment = Alignment(horizontal="center", vertical="center")
    p[f"B{r}"] = f"=SUMIFS(請求台帳!$I$5:$I${4+N},{cond})"
    p[f"C{r}"] = f"=SUMIFS(請求台帳!$L$5:$L${4+N},{cond})"
    p[f"D{r}"] = f"=SUMIFS(請求台帳!$M$5:$M${4+N},{cond})"
    p[f"E{r}"] = f'=SUMIFS(請求台帳!$M$5:$M${4+N},{cond},{DUE},"<"&TODAY())'
    p[f"F{r}"] = f"=COUNTIFS({cond})"
TR = HR + 16
p[f"A{TR}"] = "合計"
for col in "BCDEF": p[f"{col}{TR}"] = f"=SUM({col}{HR+1}:{col}{HR+15})"
for ci in range(1, 7):
    cell = p.cell(row=TR, column=ci); cell.font = F(bold=True, size=10); cell.fill = fill(NAVY_L)
    cell.border = Border(top=Side(style="medium", color=NAVY), bottom=thin, left=thin, right=thin)
    if ci > 1: cell.number_format = YEN if ci < 6 else '0"件"'
p.conditional_formatting.add(f"E{HR+1}:E{HR+15}", FormulaRule(formula=[f"$E{HR+1}>0"], fill=fill(SHU_L), font=Font(color="C8402B", bold=True)))
p.conditional_formatting.add(f"A{HR+1}:F{HR+15}", FormulaRule(formula=[f'AND(YEAR($A{HR+1})=YEAR(TODAY()),MONTH($A{HR+1})=MONTH(TODAY()))'], font=Font(color=NAVY, bold=True)))
pc = BarChart(); pc.type = "col"; pc.grouping = "stacked"; pc.overlap = 100; pc.title = "月別の入金予定（入金済と未入金）"; pc.style = 10
pc.add_data(Reference(p, min_col=3, min_row=HR, max_row=HR + 15), titles_from_data=True)
pc.add_data(Reference(p, min_col=4, min_row=HR, max_row=HR + 15), titles_from_data=True)
pc.set_categories(Reference(p, min_col=1, min_row=HR + 1, max_row=HR + 15))
pc.series[0].graphicalProperties.solidFill = NAVY_M; pc.series[1].graphicalProperties.solidFill = SHU
pc.height, pc.width = 8, 22; pc.y_axis.numFmt = "#,##0"; pc.y_axis.majorGridlines = None
p.add_chart(pc, f"A{TR + 3}")
p.freeze_panes = f"B{HR+1}"

# ---------- 決算書の転記 ----------
k = wb.create_sheet("決算書の転記")
title(k, "決算書の転記", "確定申告の準備用です。「設定」の年度の1年分を、青色申告決算書（一般用）・収支内訳書の経費の並びに合わせてまとめます。売上は納品日で集計します（空欄なら発行日）。入力は不要です。", 4)
k.column_dimensions["A"].width = 26; k.column_dimensions["B"].width = 34; k.column_dimensions["C"].width = 16; k.column_dimensions["D"].width = 44
YR_I = f'{R},">="&DATE({YEAR_REF},1,1),{R},"<"&DATE({YEAR_REF}+1,1,1)'
YR_E = f'{ER},">="&DATE({YEAR_REF},1,1),{ER},"<"&DATE({YEAR_REF}+1,1,1)'
top = [("売上（収入）金額：税込", f"=SUMIFS(請求台帳!$E$5:$E${4+N},{YR_I})+SUMIFS(請求台帳!$F$5:$F${4+N},{YR_I})+SUMIFS(請求台帳!$G$5:$G${4+N},{YR_I})", "消費税の免税事業者は、税込の金額で計上するのが一般的です。"),
       ("売上（収入）金額：税抜", f"=SUMIFS(請求台帳!$E$5:$E${4+N},{YR_I})+SUMIFS(請求台帳!$F$5:$F${4+N},{YR_I})", "課税事業者で税抜経理をしている場合はこちら。"),
       ("源泉徴収税額の合計", f"=SUMIFS(請求台帳!$H$5:$H${4+N},{YR_I})", "確定申告書の「源泉徴収税額」と、届いた支払調書の合計の確認に。"),
       ("経費の合計（税込）", f"=SUMIFS(経費帳!$E$5:$E${4+N},{YR_E})", "下の表の合計と一致します。")]
for i, (a, fm, note) in enumerate(top, 4):
    k.cell(row=i, column=1, value=a).font = F(bold=True, size=10)
    k.cell(row=i, column=1).fill = fill(NAVY_L); k.cell(row=i, column=1).border = B
    k.cell(row=i, column=1).alignment = Alignment(vertical="center", indent=1)
    k.merge_cells(start_row=i, start_column=2, end_row=i, end_column=3)
    v = k.cell(row=i, column=2, value=fm); v.number_format = YEN; v.fill = CALC; v.border = B
    v.font = F(size=12, bold=True, color=NAVY); v.alignment = Alignment(horizontal="right", vertical="center")
    k.cell(row=i, column=3).border = B
    k.cell(row=i, column=4, value=note).font = F(size=9, color="6B7280")
    k.cell(row=i, column=4).alignment = Alignment(wrap_text=True, vertical="center")
    k.row_dimensions[i].height = 26
KH = 9
header(k, KH, ["決算書の科目", "この台帳の勘定科目", "年間の金額", "メモ"], [26, 34, 16, 44])
MAP = [("租税公課", ["租税公課"], ""), ("荷造運賃", ["荷造運賃"], ""), ("水道光熱費", ["水道光熱費"], "自宅兼用は事業で使った割合の金額"),
       ("旅費交通費", ["旅費交通費"], ""), ("通信費", ["通信費"], ""), ("広告宣伝費", ["広告宣伝費"], ""), ("接待交際費", ["接待交際費"], ""),
       ("損害保険料", ["損害保険料"], ""), ("修繕費", ["修繕費"], ""), ("消耗品費", ["消耗品費"], ""),
       ("減価償却費", ["減価償却費"], "10万円以上の備品は、耐用年数に応じた計算が別に必要です"),
       ("福利厚生費", [], "従業員がいる場合"), ("給料賃金", [], "従業員がいる場合"), ("外注工賃", ["外注費"], ""), ("利子割引料", [], "事業用の借入金の利息"),
       ("地代家賃", ["地代家賃"], "自宅兼用は事業で使った割合の金額"), ("貸倒金", [], ""),
       ("（空欄に科目名を書く）会議費", ["会議費"], "決算書の空欄の行に科目名を書いて記入"), ("（空欄に科目名を書く）支払手数料", ["支払手数料"], "同上"),
       ("（空欄に科目名を書く）新聞図書費", ["新聞図書費"], "同上"), ("（空欄に科目名を書く）研修費", ["研修費"], "同上"), ("雑費", ["雑費"], "")]
r0 = KH + 1
for i, (kn, srcs, memo) in enumerate(MAP):
    r = r0 + i
    k[f"A{r}"] = kn; k[f"B{r}"] = "・".join(srcs) if srcs else "（この台帳には科目なし）"; k[f"D{r}"] = memo
    k[f"C{r}"] = ("=" + "+".join(f'SUMIFS(経費帳!$E$5:$E${4+N},経費帳!$C$5:$C${4+N},"{x}",{YR_E})' for x in srcs)) if srcs else 0
    for col in "ABCD":
        cell = k[f"{col}{r}"]; cell.border = B; cell.font = F(size=10, color=INK if srcs or col == "A" else "9CA3AF"); cell.fill = CALC
        cell.alignment = Alignment(vertical="center", wrap_text=(col == "D"))
    k[f"A{r}"].font = F(size=10, bold=True); k[f"C{r}"].number_format = YEN
KT = r0 + len(MAP)
k[f"A{KT}"] = "経費の合計"; k[f"C{KT}"] = f"=SUM(C{r0}:C{KT-1})"; k[f"D{KT}"] = f'=IF(C{KT}=$B$7,"上の「経費の合計」と一致","経費帳に勘定科目が空欄の行があります")'
for ci in range(1, 5):
    cell = k.cell(row=KT, column=ci); cell.font = F(bold=True, size=10); cell.fill = fill(NAVY_L)
    cell.border = Border(top=Side(style="medium", color=NAVY), bottom=thin, left=thin, right=thin)
k[f"C{KT}"].number_format = YEN
k.cell(row=KT + 2, column=1, value="ご注意：決算書の様式は年分によって変わることがあります。記入の前に、国税庁の手引きで最新の様式をご確認ください。判断に迷うときは税理士などの専門家にご相談ください。").font = F(size=9, color="6B7280")
k.merge_cells(start_row=KT + 2, start_column=1, end_row=KT + 2, end_column=4)
k.cell(row=KT + 2, column=1).alignment = Alignment(wrap_text=True, vertical="top"); k.row_dimensions[KT + 2].height = 30
k.freeze_panes = f"A{KH+1}"

# ---------- 勘定科目の目安 ----------
g = wb.create_sheet("勘定科目の目安")
title(g, "勘定科目の目安", "迷いやすい支出の例です。毎年同じ科目に入れることが大切です（一般的な例。判断に迷うときは税理士などにご確認ください）。", 2)
header(g, 4, ["勘定科目", "主な例"], [16, 80])
ex = ["電車・バス・タクシー代、出張の宿泊費、駐車場代", "携帯電話料金、インターネット回線、切手、サーバー・ドメイン代",
      "10万円未満の文房具・PC周辺機器・ソフト", "取引先との飲食、贈答品、慶弔費", "打ち合わせの飲食代（少人数・会議目的）",
      "ネット広告、チラシ、名刺、ホームページ制作", "振込手数料、決済サービスの手数料、仲介手数料", "外部の人に作業を依頼した費用（デザイン・ライティング等）",
      "事務所の家賃、レンタルオフィス（自宅兼用は事業割合）", "電気・ガス・水道（自宅兼用は事業割合）", "書籍、新聞、有料の記事・データベース",
      "セミナー参加費、講座の受講料", "収入印紙、事業税、固定資産税（事業分）", "事業用の火災保険、賠償責任保険",
      "事業用の機器・設備の修理代", "商品や書類の送料、梱包材", "10万円以上の備品を数年に分けて計上する分", "どれにも当てはまらない少額の支出"]
for i, (c, x) in enumerate(zip(CATS, ex), 5):
    g[f"A{i}"], g[f"B{i}"] = c, x
    for col in "AB": g[f"{col}{i}"].border = B; g[f"{col}{i}"].font = F(size=10)
    g[f"A{i}"].font = F(size=10, bold=True)

# ---------- はじめに：関連リンク（無料版は完全版への案内、完全版は姉妹サイトの道具） ----------
LINKS_FULL = [("無料の道具", "請求書をブラウザで作る・源泉徴収税や営業日の計算（時短ラボの無料ツール）", "https://matsujp.github.io/jimu-toolbox/?utm_source=daicho&utm_medium=xlsx"),
              ("メール・資料を速く", "ひとり社長の仕事が速くなるプロンプト50（時短ラボ）", "https://matsujp.github.io/jitan-lab/products/?utm_source=daicho&utm_medium=xlsx")]
LINKS_FREE = [("完全版", "経費帳・月次集計・入金予定・確定申告用の決算書の転記まで入った「ひとり事業の事務台帳」", "https://matsujp.github.io/jimu-toolbox/templates/?utm_source=daicho-free&utm_medium=xlsx#full"),
              ("無料の道具", "請求書をブラウザで作る・源泉徴収税や営業日の計算（時短ラボの無料ツール）", "https://matsujp.github.io/jimu-toolbox/?utm_source=daicho-free&utm_medium=xlsx")]
h = wb["はじめに"]
r = h.max_row + 2
h.cell(row=r, column=2, value="あわせて使える").font = F(size=12, bold=True, color=NAVY)
for col in (2, 3): h.cell(row=r, column=col).border = Border(bottom=Side(style="medium", color=NAVY_M))
for i, (k_, text, url) in enumerate(LINKS_FREE if FREE else LINKS_FULL, r + 1):
    h.cell(row=i, column=2, value=k_).font = F(size=10, bold=True)
    c = h.cell(row=i, column=3, value=text + " →"); c.hyperlink = url
    c.font = Font(name=FONT, size=10, color=SHU if (FREE and i == r + 1) else NAVY, underline="single", bold=(FREE and i == r + 1))
    h.row_dimensions[i].height = 20

for sh in wb.worksheets:
    sh.sheet_properties.tabColor = SHU if sh.title == "はじめに" else NAVY
    sh.page_setup.orientation = "landscape"; sh.page_setup.fitToWidth = 1; sh.page_setup.fitToHeight = 0
    sh.sheet_properties.pageSetUpPr.fitToPage = True
if FREE:
    for name in ["経費帳", "月次集計", "取引先別", "入金予定", "決算書の転記", "勘定科目の目安"]:
        del wb[name]
    h = wb["はじめに"]
    h["B2"] = "請求台帳（無料版）"
    h["B3"] = "請求と入金の管理を1つの表で。経費帳・月次集計・グラフ付きの完全版もあります。"
    for row in h.iter_rows(min_row=6, max_row=h.max_row, min_col=2, max_col=2):
        if row[0].value in ("5. 経費帳", "6. 月次集計", "7. 取引先別", "8. 入金予定", "9. 決算書の転記"):
            row[0].offset(column=1).value = "（完全版のみ）" + row[0].offset(column=1).value
        if row[0].value == "同じファイルで続ける":
            row[0].offset(column=1).value = "前の年の行を消さずに、そのまま下に追加していけます（台帳は300行まで）。入金済みの行は灰色になるので、未入金だけが目立ちます。"
        if row[0].value == "年ごとに分ける":
            row[0].offset(column=1).value = "① ファイルを複製して名前に年を入れる（例：請求台帳_2027）② 請求台帳の入金済みの行だけ削除し、未入金の行は残す。取引先はそのまま使えます。"
        if row[0].value == "前の年のファイル":
            row[0].offset(column=1).value = "確定申告が終わるまでは消さずに保管してください。年間の集計は完全版の「月次集計」で自動になります。"
wb.save(OUT)
print("saved", OUT)
