"""Validações estáticas do PBIP: esquemas JSON oficiais, referências de campos e DAX."""
import glob, json, os, re, sys
from referencing import Registry, Resource
from jsonschema import Draft7Validator

MIRROR = "/home/claude/mirror"
BASE_URL = "https://developer.microsoft.com/json-schemas/fabric/"
OUT = "out/pbip"

# ---------------- registro de esquemas (URL -> arquivo local)
recursos = []
for f in glob.glob(f"{MIRROR}/**/*.json", recursive=True):
    rel = os.path.relpath(f, MIRROR)
    doc = json.load(open(f))
    url = BASE_URL + rel
    recursos.append((url, Resource.from_contents(doc, default_specification=__import__("referencing").jsonschema.DRAFT7)))
    if "$id" in doc: recursos.append((doc["$id"], recursos[-1][1]))
    if rel.endswith("schema-embedded.json"):
        recursos.append((BASE_URL + rel.replace("schema-embedded.json", "schema.embedded.json"), recursos[-1][1]))
reg = Registry().with_resources(recursos)

erros = 0; n = 0
for f in glob.glob(f"{OUT}/**/*.json", recursive=True) + glob.glob(f"{OUT}/**/*.pbir", recursive=True) + \
         glob.glob(f"{OUT}/**/*.pbip", recursive=True) + glob.glob(f"{OUT}/**/*.pbism", recursive=True):
    if "StaticResources" in f: continue
    doc = json.load(open(f, encoding="utf-8")); url = doc.get("$schema")
    if not url: print("SEM $schema:", f); erros += 1; continue
    rel = url.replace(BASE_URL, "")
    caminho = f"{MIRROR}/{rel}"
    if not os.path.exists(caminho): print("ESQUEMA AUSENTE:", rel); erros += 1; continue
    v = Draft7Validator(json.load(open(caminho)), registry=reg)
    es = list(v.iter_errors(doc)); n += 1
    for e in es[:3]:
        erros += 1; print(f"ERRO {f}: {list(e.absolute_path)} {e.message[:300]}")
print(f"[esquemas] {n} arquivos validados, {erros} erros")

# ---------------- modelo: tabelas, colunas e medidas
modelo = {}; medidas = {}
for f in glob.glob(f"{OUT}/*.SemanticModel/definition/tables/*.tmdl"):
    txt = open(f, encoding="utf-8").read()
    t = re.search(r"^table (.+)$", txt, re.M).group(1).strip("'")
    modelo[t] = set(c.strip("'") for c in re.findall(r"^\tcolumn (.+)$", txt, re.M))
    for mm in re.finditer(r"^\tmeasure (.+?) =(.*)$", txt, re.M):
        medidas[mm.group(1).strip("'").replace("''", "'")] = t
    linhas = txt.splitlines()
    for i, l in enumerate(linhas[:-1]):
        if l.strip().startswith("///") and not linhas[i + 1].strip():
            print("TMDL: linha em branco após descrição", f, i + 1); erros += 1
print(f"[modelo] {len(modelo)} tabelas, {len(medidas)} medidas")

# ---------------- referências dos visuais
refs = 0; probs = 0
def caminhar(o):
    global refs, probs
    if isinstance(o, dict):
        for k in ("Column", "Measure"):
            if k in o and isinstance(o[k], dict) and "Property" in o[k]:
                ent = o[k]["Expression"]["SourceRef"]["Entity"]; prop = o[k]["Property"]; refs += 1
                ok = (prop in modelo.get(ent, set())) if k == "Column" else (medidas.get(prop) == ent)
                if not ok: probs += 1; print("REF INEXISTENTE:", k, ent, prop)
        for v in o.values(): caminhar(v)
    elif isinstance(o, list):
        for v in o: caminhar(v)
paginas = set(os.path.basename(os.path.dirname(p)) for p in glob.glob(f"{OUT}/*.Report/definition/pages/*/page.json"))
imgs = set(os.listdir(glob.glob(f"{OUT}/*.Report/StaticResources/RegisteredResources")[0]))
for f in glob.glob(f"{OUT}/*.Report/definition/pages/**/*.json", recursive=True):
    doc = json.load(open(f, encoding="utf-8")); caminhar(doc)
    for nav in re.findall(r'"navigationSection": \{\s*"expr": \{\s*"Literal": \{\s*"Value": "\'(\w+)\'"', open(f, encoding="utf-8").read()):
        if nav not in paginas: probs += 1; print("NAVEGAÇÃO PARA PÁGINA INEXISTENTE:", nav)
    for item in re.findall(r'"ItemName": "([^"]+)"', open(f, encoding="utf-8").read()):
        if item not in imgs: probs += 1; print("IMAGEM NÃO REGISTRADA:", item)
print(f"[visuais] {refs} referências a campos, {probs} problemas")

# ---------------- DAX: parênteses, colchetes, aspas e referências
sys.path.insert(0, "."); import medidas as MD, medidas_html  # noqa
dax_probs = 0
for x in MD.M:
    e = x["expr"]; sem_str = re.sub(r'"(?:[^"]|"")*"', '""', e)
    if e.count('"') % 2: dax_probs += 1; print("ASPAS ÍMPARES:", x["nome"])
    if sem_str.count("(") != sem_str.count(")"): dax_probs += 1; print("PARÊNTESES:", x["nome"], sem_str.count("("), sem_str.count(")"))
    vars_ = set(re.findall(r"VAR\s+(\w+)", sem_str))
    for ref in re.findall(r"(?<![\w\]'])\[([^\]]+)\]", sem_str):
        if ref.startswith("@") or ref == "Value" or ref in vars_: continue
        if ref not in medidas: dax_probs += 1; print("MEDIDA INEXISTENTE em", x["nome"], "->", ref)
    for t, c in re.findall(r"(\b\w+)\[([^\]]+)\]", sem_str):
        if t in modelo and c not in modelo[t]: dax_probs += 1; print("COLUNA INEXISTENTE em", x["nome"], "->", t, c)
        if t not in modelo and t not in ("VAR",): dax_probs += 1; print("TABELA INEXISTENTE em", x["nome"], "->", t)
    usados = set(re.findall(r"\b(_\w+)\b", sem_str)) - {"_Medidas", "_ControleCarga"}
    for u in usados - vars_:
        dax_probs += 1; print("VARIÁVEL NÃO DECLARADA em", x["nome"], "->", u)
print(f"[dax] {len(MD.M)} medidas verificadas, {dax_probs} problemas")
sys.exit(1 if (erros or probs or dax_probs) else 0)
