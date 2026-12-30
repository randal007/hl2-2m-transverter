"""Write tv.kicad_sym from the symbols embedded in the schematic."""
import re
t=open('transverter/transverter.kicad_sch').read()
i=t.index('(lib_symbols')+len('(lib_symbols');d=1;j=i;q=False
while d:
    c=t[j]
    if c=='"' and t[j-1]!='\\':q=not q
    elif not q:d+=(c=='(')-(c==')')
    j+=1
b=re.sub(r'\(symbol "tv:','(symbol "',t[i:j-1])
open('tv.kicad_sym','w').write('(kicad_symbol_lib (version 20231120) (generator "tv_gen") (generator_version "1.0")'+b+')\n')
open('transverter/sym-lib-table','w').write('(sym_lib_table\n  (version 7)\n  (lib (name "tv")(type "KiCad")(uri "${KIPRJMOD}/../tv.kicad_sym")(options "")(descr "Transverter symbols"))\n)\n')
