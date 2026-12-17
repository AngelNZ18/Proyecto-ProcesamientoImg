# A- lo de import sys no es necesario, solo lo uso  porque mis librerias estan en disco D:, no es necesario si se tiene las librerias en el disco default C:
import sys
sys.path.append('D:\\Lib\\site-packages')

#Librerias
import sys
import cv2
import numpy as np
import tkinter as tk # Tkinter para la interfaz gráfica
from tkinter import filedialog

# Función para ajustar brillo, saturación y tonalidad
def ajustar_brillo_saturacion_tonalidad(img, brillo_factor=1.0, saturacion_factor=1.0, tonalidad_factor=0):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    v = np.clip(v * brillo_factor, 0, 255).astype(np.uint8)
    s = np.clip(s * saturacion_factor, 0, 255).astype(np.uint8)
    h = (h.astype(int) + tonalidad_factor) % 180
    hsv_modificado = cv2.merge((h.astype(np.uint8), s, v))
    return cv2.cvtColor(hsv_modificado, cv2.COLOR_HSV2BGR)

# Aplicar filtro sepia
def aplicar_filtro_sepia(imagen):
    filtro_sepia = np.array([[0.272, 0.534, 0.131],
                             [0.349, 0.686, 0.168],
                             [0.393, 0.769, 0.189]])
    return cv2.transform(imagen, filtro_sepia).clip(0, 255).astype(np.uint8)

# Segmentación via color
def segmentar_por_color(imagen, color_bajo, color_alto):
    hsv = cv2.cvtColor(imagen, cv2.COLOR_BGR2HSV)
    mascara = cv2.inRange(hsv, color_bajo, color_alto)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_CLOSE, kernel)
    resultado = cv2.bitwise_and(imagen, imagen, mask=mascara)
    return resultado, mascara

# Filtro gaussiano, Sobel, y Laplaciano
def aplicar_filtros(imagen, filtro='gaussiano'):
    if filtro == 'gaussiano':
        return cv2.GaussianBlur(imagen, (15, 15), 0)
    elif filtro == 'sobel':
        grad_x = cv2.Sobel(cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY), cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY), cv2.CV_64F, 0, 1, ksize=3)
        bordes = cv2.addWeighted(np.abs(grad_x), 0.5, np.abs(grad_y), 0.5, 0)
        return cv2.cvtColor(bordes.astype(np.uint8), cv2.COLOR_GRAY2BGR)
    elif filtro == 'laplaciano':
        laplaciano = cv2.Laplacian(cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY), cv2.CV_64F)
        return cv2.cvtColor(np.abs(laplaciano).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    return imagen

# Detección de objetos 
def detectar_rostros(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    clasificador = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml') 
    rostros = clasificador.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5) 
    for (x, y, w, h) in rostros:
        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
    return frame

# Función para capturar y guardar la imagen actual
def capturar_y_guardar(frame):
    ruta_guardado = filedialog.asksaveasfilename(defaultextension=".jpg", filetypes=[("JPEG files", ".jpg"), ("All files", ".*")])
    if ruta_guardado:
        cv2.imwrite(ruta_guardado, frame)
        print(f"Imagen guardada en {ruta_guardado}")

'''
# Cargar y editar una imagen
def cargar_y_editar():
    global frame, modo_imagen
    ruta_imagen = filedialog.askopenfilename(filetypes=[("Image files", ".jpg;.png;*.bmp")])
    if ruta_imagen:
        frame = cv2.imread(ruta_imagen)
        modo_imagen = True
'''

# Botones de la interfaz
def aplicar_sepia():
    global filtro_aplicado
    filtro_aplicado = 'sepia'

def aplicar_gaussiano():
    global filtro_aplicado
    filtro_aplicado = 'gaussiano'

def aplicar_sobel():
    global filtro_aplicado
    filtro_aplicado = 'sobel'

def aplicar_laplaciano():
    global filtro_aplicado
    filtro_aplicado = 'laplaciano'

def activar_segmentacion():
    global filtro_aplicado, color_bajo, color_alto
    filtro_aplicado = 'segmentacion'
    color_bajo = np.array([0, 100, 100])
    color_alto = np.array([10, 255, 255])

def activar_haar():
    global filtro_aplicado
    filtro_aplicado = 'haar'

def quitar_filtro(): # Quita el filtro actual. 
 #A- No necesario actualment con las modificaciones que hice
    global filtro_aplicado
    filtro_aplicado = None

def salir():
    global running
    running = False
    root.destroy()

def main():
    global filtro_aplicado, running, root, frame, modo_imagen, brillo_slider, saturacion_slider, tonalidad_slider
    filtro_aplicado = None
    running = True
    modo_imagen = False

    cap = cv2.VideoCapture(0)

    root = tk.Tk()
    root.title("Sistema de Procesamiento de Imágenes en Tiempo Real")

    # Sliders para brillo, saturación y tonalidad
    tk.Label(root, text="Brillo").pack()
    brillo_slider = tk.Scale(root, from_=0.5, to=2.0, resolution=0.1, orient="horizontal")
    brillo_slider.set(1.0)
    brillo_slider.pack()

    tk.Label(root, text="Saturación").pack()
    saturacion_slider = tk.Scale(root, from_=0.5, to=2.0, resolution=0.1, orient="horizontal")
    saturacion_slider.set(1.0)
    saturacion_slider.pack()

    tk.Label(root, text="Tonalidad (Hue)").pack()
    tonalidad_slider = tk.Scale(root, from_=-90, to=90, resolution=1, orient="horizontal")
    tonalidad_slider.set(0)
    tonalidad_slider.pack()

    # Botones
    tk.Button(root, text="Aplicar filtro sepia", command=aplicar_sepia).pack()
    tk.Button(root, text="Aplicar filtro gaussiano", command=aplicar_gaussiano).pack()
    tk.Button(root, text="Aplicar bordes Sobel", command=aplicar_sobel).pack()
    tk.Button(root, text="Aplicar Laplaciano", command=aplicar_laplaciano).pack()
    tk.Button(root, text="Segmentación por color", command=activar_segmentacion).pack()
    tk.Button(root, text="Detección de rostros (Haar)", command=activar_haar).pack()
    #tk.Button(root, text="Cargar y editar imagen", command=cargar_y_editar).pack()
    tk.Button(root, text="Capturar y guardar imagen", command=lambda: capturar_y_guardar(frame)).pack()
    tk.Button(root, text="Quitar filtro actual", command=quitar_filtro).pack()
    tk.Button(root, text="Salir", command=salir).pack()

    while running:
        if not modo_imagen:
            ret, frame = cap.read()
            if not ret:
                print("Error al capturar video.")
                break

        if filtro_aplicado == 'sepia':
            frame = aplicar_filtro_sepia(frame)
        elif filtro_aplicado in ['gaussiano', 'sobel', 'laplaciano']:
            frame = aplicar_filtros(frame, filtro=filtro_aplicado)
        elif filtro_aplicado == 'segmentacion':
            frame, _ = segmentar_por_color(frame, color_bajo, color_alto)
        elif filtro_aplicado == 'haar':
            frame = detectar_rostros(frame)

        # Ajustar brillo, saturación y tonalidad
        brillo = brillo_slider.get()
        saturacion = saturacion_slider.get()
        tonalidad = tonalidad_slider.get()
        frame = ajustar_brillo_saturacion_tonalidad(frame, brillo, saturacion, tonalidad)

        cv2.imshow("Cabina de fotos", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        root.update()

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
