# 🐍 Snake Rush

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame-2.6%2B-orange?logo=pygame)](https://www.pygame.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> Um jogo da cobrinha moderno, estiloso e cheio de efeitos visuais — feito com Pygame e Programação Orientada a Objetos.

![Snake Rush Launcher](screenshots/launcher.png)


![Snake Rush Gameplay](screenshots/gameplay.png)

---

## 👨‍💻 **CRÉDITOS**

**Autor & Desenvolvedor:**  
**Raphael Lopes** 

---

## ✨ Recursos

- 🐍 Cobra com efeitos degradê e olhos animados
- 🍎 Comida com pulsação e brilho
- 💥 Partículas ao comer
- 🚧 Obstáculos que mudam de posição
- 🔊 Sons gerados por código (sem arquivos externos)
- 🎮 Controles por setas do teclado
- 🖱️ Inicia apenas com clique no botão (sem ENTER)
- 🖼️ Fundo com imagem da cobra (ou fallback vetorial)

---

## 🛠️ **TECNOLOGIAS UTILIZADAS**

- **Linguagem:** Python 3.x
- **Biblioteca:** Pygame 2.6+ (para gráficos, som e eventos)
- **Arquitetura:** Programação Orientada a Objetos (POO) — classes `Snake`, `Food`, `Obstacle`, `GamePlay`, `Launcher`
- **Sons:** Gerados dinamicamente com `numpy` (fallback silencioso se não instalado)
- **Design:** Efeitos de pulsação, partículas, gradiente de fundo, overlay translúcido

---

## ▶️ COMO INSTALAR E EXECUTAR

### ⚙️ Requisitos

- Python 3.8+
- Pygame (`pip install pygame`)

> **Recomendado (para sons):**  
> NumPy (`pip install numpy`)

---

### 📥 Passo 1: Clone o repositório

Abra o terminal e execute:

```bash
git clone https://github.com/Raphaellopes-dev/snake-rush.git
cd snake-rush

📦 Passo 2: Instale as dependências
pip install pygame
pip install numpy

🎮 Passo 3: Execute o jogo
cd src
python snake_rush.py

✅ Pronto! O jogo vai iniciar com a tela inicial.