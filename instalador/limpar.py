"""Tira do pacote o que o app não usa: testes das bibliotecas, __pycache__ e os modelos de exemplo do Streamlit."""
import os, shutil, sys
B = chr(92); sp = B + B + "?" + B + os.path.abspath(sys.argv[1])
apagados = 0
for raiz, dirs, arqs in os.walk(sp, topdown=True):
    for d in list(dirs):
        if d in ("__pycache__", "tests", ".agents"):
            shutil.rmtree(os.path.join(raiz, d), ignore_errors=True); dirs.remove(d); apagados += 1
tam = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(sp) for f in fs)
longos = [os.path.join(r, f)[len(sp):] for r, _, fs in os.walk(sp) for f in fs if len(os.path.join(r, f)) - len(sp) > 140]
print("pastas apagadas", apagados, "| tamanho MB", round(tam / 1e6), "| caminhos > 140 car.:", len(longos), longos[:3])
by = {e.name: sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(e.path) for f in fs) / 1e6 for e in os.scandir(sp) if e.is_dir()}
print([(k, round(v)) for k, v in sorted(by.items(), key=lambda x: -x[1])[:12]])
