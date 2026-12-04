"""DOC-ICP-03 v7.2, Anexo II, 3.2, b, c, d. Python 3, sem dependências externas."""
import json
from datetime import datetime, date
from decimal import Decimal
from urllib.request import urlopen
from urllib.parse import urlencode

# ===== PREENCHER ANTES DE EXECUTAR =====
ANO_BALANCO = 2025
PL_INICIAL =  1693.13   # Ex.: 250000.00, ANO_BALANCO - 1
PL_FINAL = 14236.66     # Ex.: 300000.00, ANO_BALANCO
LUCRO_LIQUIDO = 12460.15  # Prejuízo deve ser negativo
# Alínea c: preencher apenas se necessário. Valores de encerramento e resultado.
# O exercício mais recente é preenchido automaticamente pelos dados acima.
HISTORICO = {
    ANO_BALANCO - 4: (3120.19, 2884.80),  # (PL final, lucro/prejuízo) 2021
    ANO_BALANCO - 3: (9504.08, 6312.14),  # 2022
    ANO_BALANCO - 2: (3829.35, 6666.72),  # 2023
    ANO_BALANCO - 1: (1693.13, 2761.24),  # 2024
}
# ======================================
LIMITE_PL = Decimal('200000')
BASE = 'https://api.bcb.gov.br/dados/serie/bcdata.sgs.256/dados'

def D(valor):
    v = Decimal(str(valor))
    if not v.is_finite():
        raise ValueError('Valor contábil não finito.')
    return v

def media(valores):
    return sum(valores, Decimal(0)) / len(valores)

def consultar_tjlp(inicio, fim):
    url = BASE + '?' + urlencode({'formato':'json', 'dataInicial':f'01/01/{inicio}', 'dataFinal':f'31/12/{fim}'})
    with urlopen(url, timeout=30) as resposta:
        dados = json.load(resposta)
    taxas = {}
    for registro in dados:
        dt = datetime.strptime(registro['data'], '%d/%m/%Y')
        chave = (dt.year, dt.month)
        if chave in taxas:
            raise ValueError(f'Registro mensal duplicado: {chave}')
        taxas[chave] = D(registro['valor'])
    esperado = {(a,m) for a in range(inicio,fim+1) for m in range(1,13)}
    if set(taxas) != esperado:
        raise ValueError(f'Série incompleta ou inesperada. Meses ausentes: {sorted(esperado-set(taxas))}')
    print(f'Fonte: {url}')
    for (a,m), taxa in sorted(taxas.items()):
        print(f'  {m:02d}/{a}: {taxa:.4f}% a.a.')
    return list(taxas.values())

def rspl(ll, pl):
    if pl <= 0:
        print('PL médio não positivo: RSPL não utilizado para conclusão automática.')
        return None
    return 100 * ll / pl

def avaliar_d(rotulo, retorno, referencia, pl_final):
    print(f'\nAlínea d — com base na alínea {rotulo}:')
    if retorno is None:
        print('Inconclusivo: RSPL não utilizável.')
        return False
    if not (0 < retorno < referencia):
        print('Não aplicável: exige rentabilidade positiva e inferior à TJLP.')
        return False
    print(f'PL final: R$ {pl_final:.2f}; mínimo: R$ {LIMITE_PL:.2f}')
    atende = pl_final >= LIMITE_PL
    print('ATENDE à alínea d (sujeito à comprovação documental).' if atende else 'NÃO ATENDE à alínea d.')
    return atende

def main():
    print('DOC-ICP-03 — Anexo II, item 3.2, alíneas b, c e d')
    print('\nPreencha no código, sem separador de milhar e com ponto decimal:')
    print(f'ANO_BALANCO: ano do último exercício exigível (atual: {ANO_BALANCO})')
    print(f'PL_INICIAL: PL de abertura de {ANO_BALANCO} (atual: {PL_INICIAL})')
    print(f'PL_FINAL: PL de encerramento de {ANO_BALANCO} (atual: {PL_FINAL})')
    print(f'LUCRO_LIQUIDO: resultado de {ANO_BALANCO}, negativo se prejuízo (atual: {LUCRO_LIQUIDO})')
    print('HISTORICO: PL final e resultado de cada um dos quatro exercícios anteriores, se necessária a alínea c:')
    for a, valores in sorted(HISTORICO.items()):
        print(f'  {a}: {valores}')
    if not isinstance(ANO_BALANCO, int) or not 1995 <= ANO_BALANCO < date.today().year:
        raise ValueError('Informe um ano civil completo, a partir de 1995.')
    if any(v is None for v in (PL_INICIAL, PL_FINAL, LUCRO_LIQUIDO)):
        print('\nDados obrigatórios não preenchidos. Edite o código e execute novamente.')
        return
    pi, pf, ll = map(D, (PL_INICIAL, PL_FINAL, LUCRO_LIQUIDO))
    print('\nAlínea b — último exercício')
    tj_b = media(consultar_tjlp(ANO_BALANCO, ANO_BALANCO))
    pl_b = media([pi,pf])
    r_b = rspl(ll,pl_b)
    print(f'PL médio: R$ {pl_b:.2f}; resultado líquido: R$ {ll:.2f}')
    print(f'TJLP média: {tj_b:.6f}%')
    if r_b is not None:
        print(f'RSPL: {r_b:.6f}%')
    if r_b is not None and r_b >= tj_b and ll >= 0:
        print('ATENDE à alínea b. Alíneas c e d dispensáveis.')
        return
    print('Alínea b: não demonstrado o atendimento automático.')
    print('\nAlínea c — recomenda-se a avaliação alternativa dos cinco exercícios (facultativa).')
    anos = range(ANO_BALANCO-4, ANO_BALANCO)
    completo = all(a in HISTORICO and len(HISTORICO[a]) == 2 and all(v is not None for v in HISTORICO[a]) for a in anos)
    r_c = tj_c = None
    atende_c = False
    if completo:
        pares = [tuple(map(D,HISTORICO[a])) for a in anos] + [(pf,ll)]
        pl_c = media([p for p,l in pares]); ll_c = media([l for p,l in pares])
        tj_c = min(consultar_tjlp(ANO_BALANCO-4, ANO_BALANCO))
        r_c = rspl(ll_c,pl_c)
        print(f'PL médio dos cinco balanços: R$ {pl_c:.2f}')
        print(f'Resultado líquido médio: R$ {ll_c:.2f}; menor TJLP: {tj_c:.6f}%')
        if r_c is not None:
            print(f'RSPL dos cinco exercícios: {r_c:.6f}%')
            atende_c = r_c >= tj_c
        print('ATENDE à alínea c.' if atende_c else 'Alínea c: atendimento não demonstrado.')
    else:
        print('PENDENTE: preencha HISTORICO para calcular a alínea c.')
    db = avaliar_d('b',r_b,tj_b,pf)
    dc = avaliar_d('c',r_c,tj_c,pf) if completo else False
    print('\nCONCLUSÃO (somente critérios numéricos b, c e d):')
    if atende_c or db or dc:
        print('ATENDE por pelo menos uma alternativa avaliada.')
    elif not completo or r_b is None or r_c is None:
        print('INCONCLUSIVO: dados pendentes ou necessidade de análise contábil individualizada.')
    else:
        print('NÃO ATENDE aos critérios numéricos avaliados.')

if __name__ == '__main__':
    try:
        main()
    except Exception as erro:
        print(f'\nERRO: {erro}. Nenhuma conclusão adicional pode ser emitida.')
        raise SystemExit(1)
