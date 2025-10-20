
import json
import os
import linecache
import javalang
import mybatis_mapper2sql
import jpype
import re
import subprocess
import jpype
import time
from parse_mapper_xml import get_mapper_mapping_information
from parse_java_mapper_ast import get_method_information



file_path="result.json"
service_interfalce_flag=False
source_service_impl_suffix=None



def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path,encoding='utf-8').read()
    return all_the_text


    

def find_method():
    argument=""
    analy_dict=json.loads(s=read_file_as_str(file_path))
    results=analy_dict['runs'][0]['results']
    find=[]
    for i in range(len(results)):
        result=results[i]
       
        messages=set(result['message']['text'].split("\n"))
        for m in messages:
            service=m.split(",")[0]
            if service_interfalce_flag:
                service=service+source_service_impl_suffix
            method=m.split(",")[1]
            find.append([service,method])
    return find
            

