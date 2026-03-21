import pyautogui as gui

opcao = gui.confirm('Escolha uma opção: ', buttons =['Excel', 'Word', 'Chrome'])
gui.hotkey('win', 'r')
gui.sleep(1)
if opcao=='Word':
    opcao='Winword'
gui.typewrite(opcao+'.exe')
gui.press('Enter')
gui.sleep(2)
gui.click(x=400, y=183)
gui.sleep(2)
gui.typewrite(f' {opcao} foi aberto automáticamante')

#print(gui.position())
"""
gui.sleep(3)
x, y = gui.position()
print(f"As coordenadas do mouse: ({x}, {y})")
"""