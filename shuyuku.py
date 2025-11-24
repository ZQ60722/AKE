from flask import Flask, jsonify, request
import jieba
import re
app = Flask(__name__)
import sqlite3
import os
from docx import Document
from werkzeug.utils import secure_filename
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # 启用 CORS

def create_table(cursor,table_name):
    cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS "{table_name}" (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chinese TEXT NOT NULL,
            english TEXT NOT NULL
        )
    ''')

def insert_terms(cursor,table_name,terms):
    cursor.execute(f'DROP TABLE IF EXISTS {table_name}')
    create_table(cursor,table_name)
    for chinese,english in terms.items():
        cursor.execute(f'SELECT * FROM {table_name} WHERE chinese = ? AND english = ?',(chinese,english))
        if cursor.fetchone() is None:
            cursor.execute(f'INSERT INTO {table_name} (chinese, english) VALUES (?, ?)', (chinese,english))

#修改1，该方法全改
def load_dict(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        data = {}
        for line in lines:
            line = line.strip()
            if not line:
                continue
            match = re.match(r'([^\s]+)\s+([^\s]+)', line.strip())
            if match:
                chinese = match.group(1)
                english = match.group(2).strip()
                data[chinese] = english
            else:
                print(f"警告：无法解析行: {line}")
    return data    

def add_dict(dictpath):
    jieba.load_userdict(dictpath)
categories = {
    "材料学",
    "农学",
    "生命科学",
    "社会学",
    "心理学",
    "教育学",
    "环境科学",
    "金融",
    "旅游"
}

def main():
    conn = sqlite3.connect('terms.db')
    cursor = conn.cursor()
    base_path = "lan"
    #修改3，把路径换成csv文件的路径，类别名留着不用改  
    file_categories = {
        os.path.join(base_path, '材料学.txt'): '材料学',
        os.path.join(base_path, '农学.txt'): '农学',
        os.path.join(base_path, '生命科学.txt'): '生命科学',
        os.path.join(base_path, '社会学.txt'): '社会学',
        os.path.join(base_path, '心理学.txt'): '心理学',
        os.path.join(base_path, '教育学.txt'): '教育学',
        os.path.join(base_path, '环境科学.txt'): '环境科学',
        os.path.join(base_path, '金融.txt'): '金融',
        os.path.join(base_path, '旅游.txt'): '旅游'
    }
    
    for file, category in file_categories.items():
        dict=load_dict(file)
        create_table(cursor,category)
        insert_terms(cursor,category,dict)
    conn.commit()
    conn.close()
    print("术语库加载完成")


if __name__ == '__main__':    
    main()

