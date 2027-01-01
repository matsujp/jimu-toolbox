# 個人教室の月謝・生徒台帳（Excel / Googleスプレッドシート対応）を生成する
#   python3 ops/templates/build_gessha.py 完全版.xlsx
#   python3 ops/templates/build_gessha.py 無料版.xlsx free
import sys, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter as L

OUT = sys.argv[1]
FREE = len(sys.argv) > 2 and sys.argv[2] == "free"
YEAR = int(sys.argv[3]) if len(sys.argv) > 3 else 2026   # サンプルの入金は2026年分。3つ目の引数は検算用
# 時短ラボのブランド色（ティール・アンバー）。変数名の NAVY は旧ブランドの名残。SHU（赤）は未納の強調だけに使う
NAVY, NAVY_D, NAVY_L, NAVY_M = "0F766E", "115E59", "ECFDF9", "B7E4DC"
SHU, SHU_L = "E8553D", "FDEEEA"
ACC = "F59E0B"
OK_L = "E6F4EA"
INK, LINE, BG, GRAY = "1F2937", "E3E8EF", "F6F8FB", "E5E7EB"
FONT = "游ゴシック"
thin = Side(style="thin", color=LINE)
B = Border(left=thin, right=thin, top=thin, bottom=thin)
F = lambda **k: Font(name=FONT, color=k.pop("color", INK), **k)
fill = lambda c: PatternFill("solid", fgColor=c)
INPUT = fill("FFFFFF"); CALC = fill(BG)
YEN = '#,##0;[Red]-#,##0;"-"'
YEN0 = '#,##0;-#,##0;""'          # 0 を表示しない（空き行用）
DATE = "yyyy/mm/dd"
NS = 20 if FREE else 200           # 生徒の行数
NAME = "個人教室の月謝・生徒台帳" + ("（無料版）" if FREE else "")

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

def header(ws, row, cols, widths=None, start=1):
    for i, h in enumerate(cols, start):
        c = ws.cell(row=row, column=i, value=h)
        c.font = F(bold=True, color="FFFFFF", size=10); c.fill = fill(NAVY_D)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); c.border = B
        if widths: ws.column_dimensions[L(i)].width = widths[i - start]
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
ws.merge_cells("B2:C2"); ws["B2"] = NAME
ws["B2"].font = F(size=22, bold=True, color=NAVY); ws.row_dimensions[2].height = 40
ws.merge_cells("B3:C3"); ws["B3"] = "生徒名簿・月謝の入金・未納・振替を、1つのファイルで。（Excel／Googleスプレッドシート対応）"
ws["B3"].font = F(size=11, color="4B5563")
ws["B4"].fill = fill(ACC); ws["C4"].fill = fill(ACC); ws.row_dimensions[4].height = 4
steps = [
    ("1. 設定", "「設定」シートで、年度（西暦）・教室名・月謝の納入期限（毎月何日までに当月分を払ってもらうか）を入れます。サンプルは2026年分です。2027年の月謝を付けるときは、年度を2027に変えてからサンプルを消してください。"),
    ("2. コース", "「コース」シートに、コース名と月謝を登録します（例：個人レッスン30分 8,000円）。"),
    ("3. 生徒名簿", "生徒ごとに1行。コースを選ぶと月謝が自動で入ります。兄弟割などで金額が違う生徒は「月謝の個別設定」に金額を入れます。入会日・退会日を入れると、在籍している月だけが集計の対象になります。月の途中の入会・退会で日割りにするときは、右端の「入会月の月謝」「退会月の月謝」にその月の金額を入れます。"),
    ("4. 月謝の入金", "受け取った月謝の金額を、生徒×月のマスに入れます。期限を過ぎても足りない月は赤、受け取り済みは緑、在籍していない月は灰色になります。表の上に未納の合計と件数が出ます。"),
]
if not FREE:
    steps += [
        ("5. 振替・欠席", "欠席・振替の予定・振替済みを1行ずつ記録します。生徒別に「振替の残り」が出ます。"),
        ("6. 月次集計", "月ごとの在籍人数・月謝の予定額・入金額・未納額・入会・退会が自動で集計され、グラフになります。"),
        ("7. 生徒別", "生徒ごとの年間の月謝・入金・未納・欠席・振替の残りが1年分まとまります。"),
    ]
rows = [("使い方", None)] + steps + [
    ("色の意味", None),
    ("白いセル", "入力するところです。"),
    ("灰色のセル", "計算式が入っています。上書きしないでください（消してしまったら、上の行をコピーすると戻ります）。"),
    ("計算のきまり", None),
    ("在籍している月", "入会日がその月の末日以前で、退会日が空欄かその月の1日以降なら「在籍」とみなします。入会日が空欄なら、年度の最初から在籍とみなします。"),
    ("未納", "在籍している月で、納入期限（設定の日付）を過ぎても入金額が月謝に届かない分です。生徒名簿の「入会月の月謝」「退会月の月謝」に金額を入れた生徒は、その月だけ、その金額に届いているかで判定します。"),
    ("日割りの月", "「入会月の月謝」は入会日のある月、「退会月の月謝」は退会日のある月だけに使います。空欄ならいつもの月謝、0なら無料の月として計算します。同じ月に入会して退会したときは「入会月の月謝」を使います。"),
    ("年度の切り替え", None),
    ("年ごとにファイルを分ける", "月謝の入金のマスは1年分です。年が変わったら ① ファイルを複製して名前に年を入れる（例：月謝台帳_2027）② 新しいファイルの「設定」の年度を変える ③「月謝の入金」の白いマスの金額を消す（前の年の未納は、前の年のファイルで確認）。生徒名簿・コース・振替の記録はそのまま使えます。"),
    ("ご注意", None),
    ("", "サンプルの行（「サンプル」と書いた生徒とコース）は、確認が済んだら削除してください。"),
    ("", "生徒や保護者の個人情報を扱うファイルです。パスワードの設定や保存場所の管理をお願いします。"),
    ("", "Googleスプレッドシートで使うときは、Googleドライブにアップロードして「Googleスプレッドシートで開く」を選んでください。"),
]
if FREE:
    rows += [("完全版", None), ("", "完全版では、生徒200人まで、振替・欠席の記録、月次集計とグラフ、生徒別の年間集計が使えます。")]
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
        ws.row_dimensions[r].height = 62 if len(v) > 105 else 46 if len(v) > 80 else 30 if len(v) > 40 else 18
        if k == "灰色のセル": ws.cell(row=r, column=2).fill = CALC
    r += 1

# ---------- 設定 ----------
s = wb.create_sheet("設定"); title(s, "設定", "年度・教室名・納入期限を入れます。", 3)
s.column_dimensions["A"].width = 26; s.column_dimensions["B"].width = 34; s.column_dimensions["C"].width = 44
items = [("年度（西暦）", YEAR, "例：2027。月謝の入金・月次集計の1月〜12月がこの年になります。"),
         ("教室名", "（ここに教室名）", ""),
         ("納入期限（毎月の日）", 10, "当月分の月謝を毎月何日までに受け取るか。31＝月末。")]
for i, (k, v, note) in enumerate(items, 4):
    s.cell(row=i, column=1, value=k).font = F(bold=True, size=10)
    c = s.cell(row=i, column=2, value=v); c.font = F(size=11); c.border = B; c.fill = INPUT
    s.cell(row=i, column=3, value=note).font = F(size=9, color="6B7280")
    s.row_dimensions[i].height = 22
dv = DataValidation(type="whole", operator="between", formula1="1", formula2="31"); s.add_data_validation(dv); dv.add("B6")
YR, DUE = "設定!$B$4", "設定!$B$6"

# ---------- コース ----------
k = wb.create_sheet("コース")
title(k, "コース", "コース名と1か月の月謝（税込）を登録します。生徒名簿でコースを選ぶと月謝が自動で入ります。", 4)
header(k, 4, ["コース名", "月謝（円）", "月の回数", "メモ"], [28, 14, 10, 40])
body(k, 5, 54, 4, set(), {2: YEN})
for r, row in enumerate([("個人レッスン30分（サンプル）", 8000, 4, ""),
                         ("個人レッスン45分（サンプル）", 11000, 4, ""),
                         ("グループ（サンプル）", 6000, 4, "定員6名")], 5):
    for c, v in enumerate(row, 1): k.cell(row=r, column=c, value=v)
k.freeze_panes = "A5"

# ---------- 生徒名簿 ----------
S1, S2 = 5, 4 + NS
g = wb.create_sheet("生徒名簿")
title(g, "生徒名簿", "白いセルに入力します。月謝はコースから自動で入ります（金額が違う生徒は「月謝の個別設定」に入力）。状態は退会日から自動で表示します。日割りの月があるときだけ、右端の2列に金額を入れます。", 14)
header(g, 4, ["生徒名", "ふりがな", "コース", "月謝の\n個別設定", "月謝", "入会日", "退会日", "保護者名", "連絡先", "支払方法", "状態", "メモ", "入会月の\n月謝（日割り）", "退会月の\n月謝（日割り）"],
       [16, 16, 26, 11, 11, 12, 12, 14, 18, 12, 8, 30, 14, 14])
body(g, S1, S2, 14, {5, 11}, {4: YEN, 5: YEN0, 6: DATE, 7: DATE, 13: '#,##0', 14: '#,##0'})
for r in range(S1, S2 + 1):
    g[f"E{r}"] = f'=IF(A{r}="",0,IF(D{r}<>"",D{r},IFERROR(VLOOKUP(C{r},コース!$A$5:$B$54,2,FALSE),0)))'
    g[f"K{r}"] = f'=IF(A{r}="","",IF(AND(G{r}<>"",G{r}<TODAY()),"退会","在籍"))'
    g[f"K{r}"].alignment = Alignment(horizontal="center", vertical="center")
sample = [("サンプル 花子", "さんぷる はなこ", "個人レッスン30分（サンプル）", None, dt.date(2025, 4, 1), None, "サンプル 母", "", "口座振替"),
          ("サンプル 太郎", "さんぷる たろう", "個人レッスン45分（サンプル）", None, dt.date(2026, 6, 15), None, "サンプル 父", "", "振込"),
          ("サンプル 次郎", "さんぷる じろう", "個人レッスン30分（サンプル）", 7000, dt.date(2026, 6, 15), None, "サンプル 父", "", "振込"),
          ("サンプル 由美", "さんぷる ゆみ", "グループ（サンプル）", None, dt.date(2024, 9, 1), dt.date(2026, 8, 31), "", "", "現金"),
          ("サンプル 健", "さんぷる けん", "グループ（サンプル）", None, dt.date(2026, 10, 1), None, "", "", "現金")]
for r, row in enumerate(sample, S1):
    for c, v in zip([1, 2, 3, 4, 6, 7, 8, 9, 10], row):
        if v is not None: g.cell(row=r, column=c, value=v)
g.cell(row=S1 + 2, column=12, value="兄弟割（サンプル）")
dv = DataValidation(type="list", formula1="=コース!$A$5:$A$54", allow_blank=True); g.add_data_validation(dv); dv.add(f"C{S1}:C{S2}")
dv = DataValidation(type="list", formula1='"口座振替,振込,現金,カード,その他"', allow_blank=True); g.add_data_validation(dv); dv.add(f"J{S1}:J{S2}")
dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                    showErrorMessage=True, errorTitle="金額を入力", error="その月の月謝を数字で入れてください（例：4000）。日割りがなければ空欄のままにします。")
g.add_data_validation(dv); dv.add(f"M{S1}:N{S2}")
g.conditional_formatting.add(f"A{S1}:N{S2}", FormulaRule(formula=[f'$K{S1}="退会"'], font=Font(color="9CA3AF")))
g.freeze_panes = "B5"; g.auto_filter.ref = f"A4:N{S2}"

# ---------- 月謝の入金 ----------
HR, R1 = 7, 8
R2 = R1 + NS - 1
MC = list(range(6, 18))           # F..Q = 1〜12月
m = wb.create_sheet("月謝の入金")
title(m, "月謝の入金", "受け取った月謝の金額を、生徒×月のマスに入れます（白いセル）。赤＝期限を過ぎて足りない月、緑＝受け取り済み、灰色＝在籍していない月。", 21)
# 上部の集計
first, last = L(MC[0]), L(MC[-1])
sumcells = [("A3", None, "期限を過ぎた未納", "B3", None, f"=SUM(T{R1}:T{R2})", YEN),
            ("D3", "E3", "未納の件数（月）", "F3", "G3", f'=SUM(U{R1}:U{R2})&"件"', None),
            ("H3", "I3", "今月の入金", "J3", "K3", f"=SUMPRODUCT(({first}{HR}:{last}{HR}=DATE(YEAR(TODAY()),MONTH(TODAY()),1))*{first}{R1}:{last}{R2})", YEN)]
for lab, lab2, text, val, val2, f_, fmt in sumcells:
    m[lab] = text; m[lab].font = F(bold=True, size=10); m[lab].fill = fill(NAVY_L); m[lab].alignment = Alignment(vertical="center", indent=1)
    if lab2: m.merge_cells(f"{lab}:{lab2}")
    m[val] = f_; m[val].font = F(bold=True, size=14, color=SHU if "未納" in text else NAVY)
    m[val].alignment = Alignment(horizontal="right", vertical="center"); m[val].border = B
    if fmt: m[val].number_format = fmt
    if val2: m.merge_cells(f"{val}:{val2}")
m.row_dimensions[3].height = 30
# 納入期限・月末（計算用の行）
m.cell(row=5, column=5, value="納入期限").font = F(size=9, color="6B7280")
m.cell(row=6, column=5, value="月末").font = F(size=9, color="6B7280")
for i, c in enumerate(MC, 1):
    col = L(c)
    m.cell(row=HR, column=c, value=f"=DATE({YR},{i},1)")
    m.cell(row=6, column=c, value=f"=EOMONTH({col}{HR},0)")
    m.cell(row=5, column=c, value=f"=IF({DUE}>=31,EOMONTH({col}{HR},0),MIN(DATE({YR},{i},{DUE}),EOMONTH({col}{HR},0)))")
    for rr in (5, 6):
        m.cell(row=rr, column=c).number_format = "m/d"; m.cell(row=rr, column=c).font = F(size=9, color="6B7280")
        m.cell(row=rr, column=c).alignment = Alignment(horizontal="center")
m.row_dimensions[6].hidden = True
# 設定の年度が今年と違うときの案内（年明けに年度を変え忘れると、今年の入金が前の年のマスに入るため）
m.merge_cells("A4:Q4")
m["A4"] = f'=IF({YR}=YEAR(TODAY()),"","※ この表は"&{YR}&"年分です。"&YEAR(TODAY())&"年の月謝を付けるときは、「設定」の年度を変えてください。")'
m["A4"].font = F(bold=True, size=10, color="C8402B"); m["A4"].alignment = Alignment(vertical="center", indent=1)
m.row_dimensions[4].height = 20
header(m, HR, ["生徒名", "コース", "月謝", "入会日", "退会日"] + [None] * 12 + ["年間の\n月謝", "入金\n合計", "未納\n（期限超過）", "未納の\n月数", "入会月の\n差引", "退会月の\n差引"],
       [16, 27, 10, 11, 11] + [9.5] * 12 + [11, 11, 12, 8, 10, 10])
# V・W：日割りの月に、いつもの月謝から引く額（計算用。非表示）
for c in "VW": m.column_dimensions[c].hidden = True
for c in MC: m.cell(row=HR, column=c).number_format = 'm"月"'
body(m, R1, R2, 23, {1, 2, 3, 4, 5, 18, 19, 20, 21, 22, 23}, {3: YEN0, 4: DATE, 5: DATE, **{c: YEN for c in MC}, 18: YEN0, 19: YEN0, 20: YEN0, 21: '0;-0;""', 22: YEN0, 23: YEN0})
rng = f"{first}$" + f"{HR}:{last}${HR}"
ENR = lambda r: f"(($D{r}=\"\")+($D{r}<={first}$6:{last}$6)>0)*(($E{r}=\"\")+($E{r}>={first}${HR}:{last}${HR})>0)"
# その月が入会月（D列）・退会月（E列）か。空欄は 0 になる
INM = lambda c, r: f"(${c}{r}>={first}${HR}:{last}${HR})*(${c}{r}<={first}$6:{last}$6)"
for i, r in enumerate(range(R1, R2 + 1)):
    gr = S1 + i
    m[f"A{r}"] = f'=IF(生徒名簿!A{gr}="","",生徒名簿!A{gr})'
    m[f"B{r}"] = f'=IF(生徒名簿!A{gr}="","",生徒名簿!C{gr})'
    m[f"C{r}"] = f"=生徒名簿!E{gr}"
    m[f"D{r}"] = f'=IF(生徒名簿!F{gr}="","",生徒名簿!F{gr})'
    m[f"E{r}"] = f'=IF(生徒名簿!G{gr}="","",生徒名簿!G{gr})'
    due = f"(TODAY()>{first}$5:{last}$5)"
    short = f"($C{r}-$V{r}*{INM('D', r)}-$W{r}*{INM('E', r)}-{first}{r}:{last}{r})"
    m[f"V{r}"] = f'=IF(OR($A{r}="",生徒名簿!F{gr}="",生徒名簿!M{gr}=""),0,$C{r}-生徒名簿!M{gr})'
    m[f"W{r}"] = (f'=IF(OR($A{r}="",生徒名簿!G{gr}="",生徒名簿!N{gr}=""),0,IF(AND(生徒名簿!F{gr}<>"",生徒名簿!M{gr}<>"",'
                  f'YEAR(生徒名簿!F{gr})*12+MONTH(生徒名簿!F{gr})=YEAR(生徒名簿!G{gr})*12+MONTH(生徒名簿!G{gr})),0,$C{r}-生徒名簿!N{gr}))')
    m[f"R{r}"] = f'=IF($A{r}="",0,$C{r}*SUMPRODUCT({ENR(r)})-$V{r}*SUMPRODUCT({INM("D", r)})-$W{r}*SUMPRODUCT({INM("E", r)}))'
    m[f"S{r}"] = f"=SUM({first}{r}:{last}{r})"
    m[f"T{r}"] = f'=IF($A{r}="",0,SUMPRODUCT({ENR(r)}*{due}*({short}>0)*{short}))'
    m[f"U{r}"] = f'=IF($A{r}="",0,SUMPRODUCT({ENR(r)}*{due}*({short}>0)))'
cell_enr = f'AND($A{R1}<>"",OR($D{R1}="",$D{R1}<={first}$6),OR($E{R1}="",$E{R1}>={first}${HR}))'
area = f"{first}{R1}:{last}{R2}"
fee = f"($C{R1}-$V{R1}*($D{R1}>={first}${HR})*($D{R1}<={first}$6)-$W{R1}*($E{R1}>={first}${HR})*($E{R1}<={first}$6))"
m.conditional_formatting.add(area, FormulaRule(formula=[f'AND($A{R1}<>"",NOT({cell_enr}))'], fill=fill(GRAY), font=Font(color="9CA3AF")))
m.conditional_formatting.add(area, FormulaRule(formula=[f'AND({cell_enr},$C{R1}>0,OR({fee}=0,N({first}{R1})>0),N({first}{R1})>={fee})'], fill=fill(OK_L), font=Font(color="1E7B45")))
m.conditional_formatting.add(area, FormulaRule(formula=[f'AND({cell_enr},TODAY()>{first}$5,N({first}{R1})<{fee})'], fill=fill(SHU_L), font=Font(color="C8402B", bold=True)))
m.conditional_formatting.add(f"T{R1}:U{R2}", FormulaRule(formula=[f"$T{R1}>0"], font=Font(color="C8402B", bold=True)))
m.conditional_formatting.add(f"{first}{HR}:{last}{HR}", FormulaRule(formula=[f"AND(YEAR({first}{HR})=YEAR(TODAY()),MONTH({first}{HR})=MONTH(TODAY()))"], fill=fill(ACC)))
dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                    showErrorMessage=True, errorTitle="金額を入力", error="受け取った金額を数字で入れてください（例：8000）。")
m.add_data_validation(dv); dv.add(area)
# サンプルの入金（2026年）
pays = {0: {i: 8000 for i in range(1, 12)}, 1: {i: 11000 for i in range(6, 12)}, 2: {i: 7000 for i in range(6, 11)},
        3: {i: 6000 for i in range(1, 9)}, 4: {10: 6000, 11: 3000}}
for si, mp in pays.items():
    for mo, v in mp.items(): m.cell(row=R1 + si, column=MC[mo - 1], value=v)
m.freeze_panes = f"F{R1}"

if not FREE:
    # ---------- 振替・欠席 ----------
    NF = 500
    fr = wb.create_sheet("振替・欠席")
    title(fr, "振替・欠席", "欠席や振替を1行ずつ記録します。種別：欠席（振替なし）／振替待ち（後で振替する欠席）／振替済（振替レッスンを受けた）／休講（教室の都合）。", 5)
    header(fr, 4, ["日付", "生徒名", "種別", "振替した日", "メモ"], [12, 16, 12, 12, 40])
    body(fr, 5, 4 + NF, 5, set(), {1: DATE, 4: DATE})
    for r, row in enumerate([(dt.date(2026, 11, 7), "サンプル 花子", "振替待ち", None, "体調不良"),
                             (dt.date(2026, 11, 14), "サンプル 太郎", "振替済", dt.date(2026, 11, 21), ""),
                             (dt.date(2026, 12, 5), "サンプル 花子", "欠席", None, "")], 5):
        for c, v in enumerate(row, 1):
            if v is not None: fr.cell(row=r, column=c, value=v)
    dv = DataValidation(type="list", formula1=f"=生徒名簿!$A${S1}:$A${S2}", allow_blank=True); fr.add_data_validation(dv); dv.add(f"B5:B{4+NF}")
    dv = DataValidation(type="list", formula1='"欠席,振替待ち,振替済,休講"', allow_blank=True); fr.add_data_validation(dv); dv.add(f"C5:C{4+NF}")
    fr.conditional_formatting.add(f"A5:E{4+NF}", FormulaRule(formula=['$C5="振替待ち"'], fill=fill(NAVY_L), font=Font(color=NAVY, bold=True)))
    fr.freeze_panes = "A5"; fr.auto_filter.ref = f"A4:E{4+NF}"
    FRR = f"振替・欠席!$B$5:$B${4+NF}"; FRC = f"振替・欠席!$C$5:$C${4+NF}"; FRD = f"振替・欠席!$A$5:$A${4+NF}"

    # ---------- 月次集計 ----------
    t = wb.create_sheet("月次集計")
    title(t, "月次集計", "「設定」の年度の1月〜12月を自動で集計します。入力は不要です。", 8)
    header(t, 4, ["月", "在籍人数", "月謝の予定額", "入金額", "未納\n（期限超過）", "入会", "退会", "欠席・振替\nの記録"], [14, 10, 14, 14, 14, 8, 8, 12])
    body(t, 5, 17, 8, set(range(1, 9)), {1: 'yyyy"年"m"月"', 3: YEN, 4: YEN, 5: YEN, 2: '0"人"', 6: '0"人"', 7: '0"人"'})
    GA, GE, GF, GG = (f"生徒名簿!${c}${S1}:${c}${S2}" for c in "AEFG")
    for i in range(12):
        r = 5 + i; col = L(MC[i])
        S_, E_ = f"$A{r}", f"EOMONTH($A{r},0)"
        enr = f'({GA}<>"")*(({GF}="")+({GF}<={E_})>0)*(({GG}="")+({GG}>={S_})>0)'
        t[f"A{r}"] = f"=DATE({YR},{i+1},1)"
        t[f"B{r}"] = f"=SUMPRODUCT({enr})"
        t[f"D{r}"] = f"=SUM(月謝の入金!{col}{R1}:{col}{R2})"
        mrow = lambda x: f"月謝の入金!${x}${R1}:${x}${R2}"
        cut = "".join(f"-{mrow(v)}*({mrow(d)}>={S_})*({mrow(d)}<={E_})" for v, d in (("V", "D"), ("W", "E")))   # 日割りの差引
        t[f"C{r}"] = f"=SUMPRODUCT({enr}*{GE})+SUMPRODUCT({cut})"
        t[f"E{r}"] = (f'=SUMPRODUCT(({mrow("A")}<>"")*(({mrow("D")}="")+({mrow("D")}<={E_})>0)*(({mrow("E")}="")+({mrow("E")}>={S_})>0)'
                      f"*(TODAY()>月謝の入金!{col}$5)*(({mrow('C')}{cut}-月謝の入金!{col}${R1}:{col}${R2})>0)*({mrow('C')}{cut}-月謝の入金!{col}${R1}:{col}${R2}))")
        t[f"F{r}"] = f'=SUMPRODUCT(({GA}<>"")*({GF}>={S_})*({GF}<={E_}))'
        t[f"G{r}"] = f'=SUMPRODUCT(({GA}<>"")*({GG}>={S_})*({GG}<={E_}))'
        t[f"H{r}"] = f'=COUNTIFS({FRD},">="&{S_},{FRD},"<="&{E_})'
    t["A17"] = "年間合計"; t["A17"].font = F(bold=True, size=10)
    for c in "CDEFGH": t[f"{c}17"] = f"=SUM({c}5:{c}16)"; t[f"{c}17"].font = F(bold=True, size=10)
    t["B17"] = ""
    for c in range(1, 9): t.cell(row=17, column=c).border = Border(top=Side(style="medium", color=NAVY), left=thin, right=thin, bottom=thin)
    t.conditional_formatting.add("A5:H16", FormulaRule(formula=["AND(YEAR($A5)=YEAR(TODAY()),MONTH($A5)=MONTH(TODAY()))"], font=Font(color=NAVY, bold=True)))
    ch = BarChart(); ch.type = "col"; ch.title = "月別の月謝（予定額と入金額）"; ch.style = 10
    ch.add_data(Reference(t, min_col=3, min_row=4, max_col=4, max_row=16), titles_from_data=True)
    ch.set_categories(Reference(t, min_col=1, min_row=5, max_row=16))
    ch.height, ch.width = 8, 22; ch.y_axis.scaling.min = 0; ch.x_axis.delete = False; ch.y_axis.delete = False; ch.y_axis.numFmt = "#,##0"; ch.x_axis.number_format = 'm"月"'
    ch.series[0].graphicalProperties.solidFill = NAVY_M; ch.series[1].graphicalProperties.solidFill = NAVY
    t.add_chart(ch, "A20")
    t.freeze_panes = "B5"

    # ---------- 生徒別 ----------
    p = wb.create_sheet("生徒別")
    title(p, "生徒別", "生徒ごとの年間の月謝・入金・未納と、欠席・振替の回数です。入力は不要です。", 9)
    header(p, 4, ["生徒名", "状態", "年間の月謝", "入金合計", "未納\n（期限超過）", "欠席", "振替待ち", "振替済", "振替の残り"], [16, 8, 13, 13, 13, 8, 9, 9, 10])
    body(p, 5, 4 + NS, 9, set(range(1, 10)), {3: YEN0, 4: YEN0, 5: YEN0, 6: '0;-0;""', 7: '0;-0;""', 8: '0;-0;""', 9: '0;-0;""'})
    for i in range(NS):
        r, gr, mr = 5 + i, S1 + i, R1 + i
        p[f"A{r}"] = f'=IF(生徒名簿!A{gr}="","",生徒名簿!A{gr})'
        p[f"B{r}"] = f"=生徒名簿!K{gr}"
        p[f"C{r}"] = f"=月謝の入金!R{mr}"
        p[f"D{r}"] = f"=月謝の入金!S{mr}"
        p[f"E{r}"] = f"=月謝の入金!T{mr}"
        for col, kind in zip("FGH", ["欠席", "振替待ち", "振替済"]):
            p[f"{col}{r}"] = f'=IF($A{r}="",0,COUNTIFS({FRR},$A{r},{FRC},"{kind}"))'
        p[f"I{r}"] = f'=G{r}'
        p[f"B{r}"].alignment = Alignment(horizontal="center", vertical="center")
    p.conditional_formatting.add(f"E5:E{4+NS}", FormulaRule(formula=["$E5>0"], fill=fill(SHU_L), font=Font(color="C8402B", bold=True)))
    p.conditional_formatting.add(f"I5:I{4+NS}", FormulaRule(formula=["$I5>0"], fill=fill(NAVY_L), font=Font(color=NAVY, bold=True)))
    p.conditional_formatting.add(f"A5:I{4+NS}", FormulaRule(formula=['$B5="退会"'], font=Font(color="9CA3AF")))
    p.freeze_panes = "B5"

for w in wb.worksheets:
    w.sheet_properties.tabColor = NAVY if w.title in ("はじめに", "設定") else ("FFFFFF" if w.title in ("生徒名簿", "月謝の入金", "振替・欠席", "コース") else NAVY_M)
    # 印刷：横向き・幅を1ページに
    w.page_setup.orientation = "landscape"; w.page_setup.paperSize = w.PAPERSIZE_A4
    w.sheet_properties.pageSetUpPr.fitToPage = True; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0
wb.active = 0
wb.save(OUT)
print("saved", OUT)
