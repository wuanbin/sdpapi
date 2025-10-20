import json
import os





def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path,encoding='utf-8',errors = 'ignore').read()
    return all_the_text




def parse_api(origin_vue_path,file_path):
    origin_value=read_file_as_str(origin_vue_path)
    origin_value=origin_value[origin_value.find("<script>"):]
    analy_dict=json.loads(s=read_file_as_str(file_path))
    bindings=analy_dict['bindings']
    scripts=analy_dict['scriptAst']
    methods=[]
    data=[]
    apis=[]
    importsource=dict()
    for key in bindings:
        if bindings[key]=="data":
            data.append(key)
        if bindings[key]=="options":
            methods.append(key)
    for s in scripts:
        stype=s['type']
        if stype=="ImportDeclaration":
            api=s['source']['value'][1:]
            if api.find("/api")!=-1: 
                apimoudle=s['specifiers'][0]['local']['name']
                importsource[s['source']['value'][1:]]=apimoudle
    
    #print(importsource)
    for key in importsource:
        value=importsource[key]
        start=0
        while True:
            oresult=origin_value.find(value+".",start)
            if oresult==-1:
                break
            oresult1=origin_value.find("(",oresult+len(value+"."))
            apis.append(origin_value[oresult:oresult1])
            start=oresult1
    return apis
            
    
