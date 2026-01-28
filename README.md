### Встановлення
```
[optional] create and activate venv
pip install -e .
```

### Використання
Використання: `python main.py {command}` 
Для допомоги: `python main.py -h`

### Інше

Можна спробувати інші тайли карти. Рекомендую ці:  
OpenStreetMap (дефолт), OpenStreetMap hot, cartodb voyager

Замінити тут - src\address_map\map_creator\plotter.py
```
...
def plot(main_records, other_records, tiles="OpenStreetMap"):
...
```