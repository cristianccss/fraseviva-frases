"""Põe o pôster de cada filme do cartaz.json (campo "capa"), pela Wikidata + Wikipedia em português.
Rode: python3 capas.py   (só preenche quem ainda não tem capa)"""
import json, time, urllib.request, urllib.parse, urllib.error

UA = {"User-Agent": "InspiraFilmes/1.0 (app de frases)"}

def get(u):
    for k in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(10 * (k + 1)); continue
            raise
    return {}

def poster(f):
    for termo in [f.get("original"), f["titulo"]]:
        if not termo: continue
        r = get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
            {"action": "wbsearchentities", "search": termo, "language": "en", "type": "item", "limit": 7, "format": "json"}))
        ids = [x["id"] for x in r.get("search", [])]
        time.sleep(3)
        if not ids: continue
        ents = get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
            {"action": "wbgetentities", "ids": "|".join(ids), "props": "claims|sitelinks", "format": "json"})).get("entities", {})
        time.sleep(3)
        for i in ids:
            c = ents.get(i, {}).get("claims", {})
            filme = any(x["mainsnak"].get("datavalue", {}).get("value", {}).get("id") == "Q11424" for x in c.get("P31", []))
            anos = [x["mainsnak"].get("datavalue", {}).get("value", {}).get("time", "")[1:5] for x in c.get("P577", [])]
            if not filme or str(f.get("ano")) not in anos and str(f.get("ano", 0) - 1) not in anos: continue
            t = ents[i].get("sitelinks", {}).get("ptwiki", {}).get("title")
            if not t: continue
            q = get("https://pt.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
                {"action": "query", "prop": "pageimages", "piprop": "thumbnail", "pithumbsize": 600, "titles": t, "redirects": 1, "format": "json"}))
            time.sleep(2)
            for pg in q.get("query", {}).get("pages", {}).values():
                if pg.get("thumbnail"): return pg["thumbnail"]["source"]
    return None

D = json.load(open("cartaz.json"))
for f in D["filmes"]:
    if f.get("capa"): continue
    p = poster(f)
    if p: f["capa"] = p
    print(f["titulo"], "->", "com capa" if p else "sem capa")
    json.dump(D, open("cartaz.json", "w"), ensure_ascii=False, indent=1)
print(sum(1 for f in D["filmes"] if f.get("capa")), "de", len(D["filmes"]), "com capa")
