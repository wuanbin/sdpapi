import json
import os




def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path,encoding='utf-8',errors = 'ignore').read()
    return all_the_text




def parse_script_router(origin_vue_path,file_path):
    origin_value=read_file_as_str(origin_vue_path)
    origin_value=origin_value[origin_value.find("<script>"):]
    analy_dict=json.loads(s=read_file_as_str(file_path))
    bindings=analy_dict['bindings']
    scripts=analy_dict['scriptAst']
    methods=[]
    data=[]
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
            if api.find("/components")!=-1:
                commoudle=s['specifiers'][0]['local']['name']
                importsource[s['source']['value'][1:]]=commoudle
    
    router=[]
    start=0
    while True:
        startIndex=origin_value.find("$router.push({",start)
        if startIndex==-1:
            break
        tempm=None
        mindextemp=-1
        for m in methods:
            mindex=origin_value.rfind(m+"(",0,startIndex)
            if mindex!=-1 and mindex>mindextemp:
                mindextemp=mindex
                tempm=m
        router.append(tempm)
        endIndex=origin_value.find("})",startIndex+2)
        temp=origin_value[startIndex:endIndex].replace(" ","").replace("\r","").replace("\n","").replace("\t","")
        url=""
        if temp.find(",")!=-1:
            pass
        else:
            url=temp[temp.find("path:")+5:]
        router.append(url)
        start=endIndex
    return router
            
    
