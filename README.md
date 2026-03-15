# trainexa
Training Examination with a tech edge


### create a virtual environment 
```
 python3 -m venv env
```

### activate the virtual environment
```
 source env/bin/activate
```
### install the required packages
```
 pip install -r requirements.txt
```
### set up environment variables
* create .env file and add below line
```
OPENAI_API_KEY="abcd"
```
* set this in auth.py to use local authentication instead of ldap
```
USE_LOCAL_AUTH = True
```
* set this to choose chatgpt as LLM, else it will default to ollama local
```
USE_CHATGPT = True
```

### run the application
```
 streamlit run main.py
```
