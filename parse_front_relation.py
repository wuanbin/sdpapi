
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

def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + ' does not exist')
    all_the_text = open(file_path, encoding='utf-8').read()
    return all_the_text


def parse_front_realtion(file_path):
    argument = ''
    analy_dict = json.loads(s=read_file_as_str(file_path))
    results = analy_dict['runs'][0]['results']
    for i in range(len(results)):
        result = results[i]
        codeFlows = result['codeFlows']
        for c in range(len(codeFlows)):
            threadFlows = codeFlows[c]['threadFlows']
            for t in range(len(threadFlows)):
                locations = threadFlows[t]['locations']
                uris = []
                plines = []
                texts = []
                for l in range(len(locations)):
                    location = locations[l]['location']
                    uri = location['physicalLocation']['artifactLocation']['uri']
                    startLine = location['physicalLocation']['region']['startLine']
                    startColumn = location['physicalLocation']['region']['startColumn']
                    endColumn = location['physicalLocation']['region']['endColumn']
                    text = location['message']['text']
            if len(threadFlows) != 0:
                return True
    return False

