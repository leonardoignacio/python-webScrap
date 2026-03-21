import pyautogui as gui 

"""
x, y = gui.position()
print(f"As coordenadas do mouse: ({x}, {y})")
"""
gui.moveTo(x=77, y=1052)
gui.sleep(1)
gui.click(x=77, y=1052)
gui.sleep(1)
gui.typewrite('calc')
gui.sleep(1)
gui.press('Enter')
gui.sleep(2)
gui.typewrite('10*10')
gui.sleep(1)
gui.press('Enter')


