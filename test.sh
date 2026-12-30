#! /bin/bash

ruff check 
python3 -m unittest discover -s src
