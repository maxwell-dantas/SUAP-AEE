# SUAP-AEE

Módulo Django para cadastro de estudantes, elaboração e aprovação de PEIs,
acompanhamentos pedagógicos e painel da equipe de Atendimento Educacional
Especializado.

## Requisitos

- Python 3.12 ou superior;
- Dependências listadas em `projeto_aee/requirements.txt` (atualmente, apenas Django).

## Instalação e execução

Na raiz do repositório, crie e ative um ambiente virtual e instale as dependências:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r projeto_aee/requirements.txt
```

Inicialize o banco de dados e crie os dados de demonstração:

```bash
cd projeto_aee
python manage.py migrate
python manage.py popular_dados
```

Execute os testes e inicie o servidor:

```bash
python manage.py test
python manage.py runserver
```

A aplicação fica disponível em <http://127.0.0.1:8000/>.

## Usuários de demonstração

O comando `popular_dados` cria os grupos necessários, quatro usuários e cinco
estudantes (um inativo). Os usuários compartilham a senha `prova123`:

| Usuário | Grupo |
|---|---|
| `aee1` | `equipe_aee` |
| `coord1` | `coordenacao_aee` |
| `prof1` | `docente` |
| `prof2` | `docente` |

O usuário `prof1` fica vinculado a apenas um dos estudantes de demonstração.
O comando pode ser executado novamente para restaurar esses dados.
