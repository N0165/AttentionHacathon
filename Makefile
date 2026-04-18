.PHONY: setup run api clean test

setup:
	bash setup.sh

run:
	streamlit run app.py

api:
	uvicorn api:app --reload --host 0.0.0.0 --port 8000

clean:
	rm -rf output/* temp/*

install:
	pip install -r requirements.txt

format:
	black . --line-length 100

lint:
	flake8 . --max-line-length 100 --ignore=E501,W503
