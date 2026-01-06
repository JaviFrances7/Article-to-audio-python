from gtts import gTTS
from newspaper import Article
import sys
from langdetect import detect
import re
import os
import platform

# --------------------------------------------------------
# PEDIMOS LA URL AL USUARIO
# --------------------------------------------------------
while True:
    url = input('Escriba una URL: ')
    if len(url) > 0 and url.startswith('https://'):
        print('URL correcta')
        break
    else:
        print('URL incorrecta')

# --------------------------------------------------------
# DESCARGAMOS Y PARSEAMOS EL ARTICULO
# --------------------------------------------------------
article = Article(url)
article.download()
article.parse()

# --------------------------------------------------------
# EXTRAEMOS DATOS
# --------------------------------------------------------
texto = article.text
titulo = article.title if article.title else "audio_articulo"
autor = article.authors

# comprobamos que el texto no esté vacío
if len(texto.strip()) == 0:
    print('ERROR, texto vacío.')
    sys.exit()

# detectamos el idioma automáticamente
idioma = detect(texto)

# --------------------------------------------------------
# LIMPIAMOS EL TEXTO
# --------------------------------------------------------
texto_limpio = texto.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
texto_limpio = texto_limpio.replace('\xa0', ' ').replace('\u200b', '')
texto_limpio = re.sub(r'\s+', ' ', texto_limpio).strip()

# --------------------------------------------------------
# DIVIDIMOS EL TEXTO EN ORACIONES
# --------------------------------------------------------
oraciones = [s.strip() + '.' for s in texto_limpio.split('.') if s.strip()]

# --------------------------------------------------------
# CONCATENAMOS ORACIONES EN UN TEXTO FINAL PARA AUDIO
# --------------------------------------------------------
texto_para_audio = ' '.join(oraciones)

# --------------------------------------------------------
# DIVIDIMOS EL TEXTO EN TROZOS DE 4000 CARACTERES
# --------------------------------------------------------
max_caracteres = 4000
trozos = []
inicio = 0
while inicio < len(texto_para_audio):
    fin = inicio + max_caracteres
    trozos.append(texto_para_audio[inicio:fin])
    inicio = fin

# --------------------------------------------------------
# GENERAMOS EL MP3 FINAL
# --------------------------------------------------------
nombre_archivo_final = re.sub(r'[\\/*?:"<>|]', "", titulo).strip() + '.mp3'

# abrimos el archivo final en modo binario para escribir todos los trozos
with open(nombre_archivo_final, 'wb') as archivo_final:
    for trozo in trozos:
        tts = gTTS(text=trozo, lang=idioma)
        tts.write_to_fp(archivo_final)  # escribimos directamente al archivo

print(f'Archivo de audio generado: {nombre_archivo_final}')

# --------------------------------------------------------
# ABRIMOS EL MP3 AUTOMÁTICAMENTE
# --------------------------------------------------------
if platform.system() == "Windows":
    os.startfile(nombre_archivo_final)
elif platform.system() == "Darwin":  # Mac
    os.system(f"open '{nombre_archivo_final}'")
else:  # Linux
    os.system(f"xdg-open '{nombre_archivo_final}'")
