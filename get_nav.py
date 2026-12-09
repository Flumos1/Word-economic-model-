import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
p = r'G:\Мировая экономика модель\site\commercial.html'
t = open(p, encoding='utf-8').read()
i = t.index('<main')
j = t.index('</main>') + 7
sys.stdout.write(t[i:j][:5000])
