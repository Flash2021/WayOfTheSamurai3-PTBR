# Teclado da tela do nome (US\UI\NameInput.l, UTF-16 com linhas CRLF): troca as linhas de letras francesas
# pelas do português, com o mesmo número de caracteres. Saída: saida_extra/NameInput.l
import os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
s = open(os.path.join(R, 'orig/US/UI/NameInput.l'), 'rb').read().decode('utf-16le')
L = s.split('\r\n')
assert L[2] == 'ÉÀÈÙÂÊÎÔÛËÏÜÇŒÆ' and L[9] == 'éàèùâêîôûëïüçœæ', (L[2], L[9])
L[2] = 'ÁÀÂÃÉÊÍÓÔÕÚÇªº '
L[9] = 'áàâãéêíóôõúçªº '
n = '\r\n'.join(L)
assert len(n) == len(s)
os.makedirs(os.path.join(R, 'saida_extra'), exist_ok=True)
open(os.path.join(R, 'saida_extra/NameInput.l'), 'wb').write(n.encode('utf-16le'))
print('ok saida_extra/NameInput.l')
