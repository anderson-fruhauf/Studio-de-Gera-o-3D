# Studio de Geração 3D com Inteligência Artificial 🚀

Este projeto é um **Studio de Geração de Modelos 3D com IA**, composto por uma aplicação web moderna (Flask + HTML5/JS com visualizador 3D integrado), utilizando a API da [Tripo3D](https://www.tripo3d.ai/) para converter textos, imagens e múltiplas vistas em arquivos 3D no formato `.glb`, além de possibilitar rigging e animação automática dos modelos gerados.

---

## ✨ Funcionalidades Principais

*   **Geração Text-to-3D (Texto para 3D):** Crie modelos 3D detalhados a partir de prompts descritivos em texto.
*   **Geração Image-to-3D (Imagem para 3D):** Converta qualquer imagem de referência 2D em um modelo 3D correspondente.
*   **Geração Multiview-to-3D (Múltiplas Vistas para 3D):** Envie até 4 imagens de diferentes ângulos (Frontal, Lateral Esquerda, Traseira e Lateral Direita) para gerar modelos 3D com maior fidelidade anatômica e de textura.
*   **Rigging e Animação Baseada em IA:** Adicione esqueleto virtual (rigging) e aplique animações predefinidas (caminhar, correr, pular, cair) mapeadas inteligentemente a partir de descrições textuais.
*   **Visualizador 3D Interativo Premium:** Rotação, zoom, iluminação e controle de animações em tempo real no próprio navegador usando o componente `<model-viewer>` do Google.
*   **Histórico Local & Galeria:** Banco de dados local baseado em JSON que armazena a lista de modelos gerados, permitindo recarregar projetos anteriores instantaneamente.

---

## 📁 Estrutura do Projeto

O projeto é organizado da seguinte forma:

```text
gerador de 3d/
├── app.py                  # Servidor Flask principal (apenas definição das rotas HTTP)
├── requirements.txt        # Dependências do projeto (Flask, python-dotenv)
├── .env                    # Arquivo de configuração de chaves (API_KEY)
├── templates/
│   └── index.html          # Interface web de Studio 3D com estilo glassmorphism escuro
├── models/
│   ├── metadata.json       # Banco de dados local com histórico e metadados dos modelos gerados
│   ├── *.glb               # Arquivos 3D baixados e salvos localmente
│   └── *_source.*          # Imagens de referência salvas localmente
├── src/                    # Módulos Python internos do projeto
│   ├── __init__.py         # Inicialização do pacote python
│   ├── config.py           # Configurações globais e de caminhos
│   ├── database.py         # Leitura/escrita no histórico JSON
│   ├── tripo.py            # Chamadas e integrações com a API do Tripo3D
│   └── utils.py            # Utilitários de download e mapeamento de prompts
└── README.md               # Este arquivo de documentação
```

---

## 🛠️ Pré-requisitos e Instalação

### 1. Obter a Chave da API Tripo3D
Para utilizar o gerador, você precisa de uma chave de acesso da API Tripo3D:
1. Cadastre-se/faça login no portal de desenvolvedores do [Tripo3D AI](https://platform.tripo3d.ai/).
2. Gere ou copie sua **API Key**.

### 2. Instalação das Dependências
Certifique-se de ter o Python 3 instalado. No terminal do seu sistema, instale os pacotes necessários:

```bash
pip install -r requirements.txt
```

### 3. Configurar Variáveis de Ambiente
Crie um arquivo chamado `.env` na raiz do projeto (se já não existir) e adicione sua chave de API obtida no passo 1:

```env
API_KEY=sua_chave_api_da_tripo3d_aqui
```

---

## 🚀 Como Utilizar

Inicie o servidor Flask executando o seguinte comando:

```bash
python app.py
```

Por padrão, a aplicação estará disponível em `http://localhost:5000` no seu navegador.

A interface conta com:
*   **Painel Lateral:** Alternância entre abas de geração (Texto, Imagem, Múltiplas Vistas) e listagem do histórico de modelos gerados.
*   **Visualizador Central:** Onde o modelo 3D carregado é exibido interativamente. É possível rotacionar, aproximar e interagir.
*   **Ferramentas Adicionais:** Botão de download direto do `.glb` e menu para adicionar e reproduzir animações baseadas em texto.

---

## ⚙️ Tecnologias Utilizadas

*   **Backend:** Python, Flask (servidor leve e rotas API) e bibliotecas nativas de requisições HTTP (`urllib`).
*   **Frontend:** HTML5, CSS3 customizado (layout moderno e responsivo com efeitos de blur e gradientes no estilo dark mode premium) e JavaScript Vanilla (requisições assíncronas e manipulação dinâmica do DOM).
*   **Renderização 3D:** Google `<model-viewer>` para exibição nativa e manipulação de arquivos GLB 3D no navegador.
*   **Integração de IA:** API OpenAPI da Tripo3D (v2) para os pipelines neurais de geração e rigging de modelos 3D.
