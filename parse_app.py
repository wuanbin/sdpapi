import json
import os



file_path="Appscript.txt"


def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path).read()
    return all_the_text




def parse_app():
    analy_dict=json.loads(s=read_file_as_str(file_path))
    bindings=analy_dict['bindings']
    scripts=analy_dict['scriptAst']
    methods=[]
    data=[]
    importsource=[]
    for key in bindings:
        if bindings[key]=="data":
            data.append(key)
        if bindings[key]=="options":
            methods.append(key)
    for s in scripts:
        stype=s['type']
        if stype=="ImportDeclaration":
            api=s['source']['value'][1:]
            if api.find("/components")!=-1: 
                commoudle=s['specifiers'][0]['local']['name']
                importsource.append([s['source']['value'][1:],commoudle])
    
    #print(importsource)
    return importsource

