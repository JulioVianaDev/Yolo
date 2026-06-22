import os
import shutil

origem = "frames"
destino = "frames_sample"

os.makedirs(destino, exist_ok=True)

arquivos = sorted(os.listdir(origem))

for i, arquivo in enumerate(arquivos):
    if i % 200 == 0:  # pega 1 a cada 200
        shutil.copy(
            os.path.join(origem, arquivo),
            os.path.join(destino, arquivo)
        )

print("Pronto")