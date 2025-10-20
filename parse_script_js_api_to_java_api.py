import json
import os




def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path,encoding='utf-8',errors = 'ignore').read()
    return all_the_text




def parse_script_api(origin_vue_path,file_path):
    
    origin_value=read_file_as_str(origin_vue_path)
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
    apis_result=None
    apis_max_len=0
    for s in scripts:
        stype=s['type']
        if s['end']-s['start']>apis_max_len:
            apis_max_len=s['end']-s['start']
            apis_result=s

    js_methods=[]
    sdeclarationproperties=apis_result['declaration']['properties']
    for sd in sdeclarationproperties:
        js_methods.append(sd['key']['name'])
        
    urls=[]
    methods=[]
    start=0
    while True:
        startIndex=origin_value.find("url:",start)
        if startIndex==-1:
            break
        endIndex=origin_value.find(",",startIndex+3)
        temp=origin_value[startIndex+4:endIndex].replace(" ","").replace("\r","").replace("\n","").replace("\t","")
        temps=temp.split("+")
        i=0
        url=""
        for t in temps:
            if t.find("'")!=-1:
                url+=t
            else:
                url+="{"+str(i)+"}"
                i+=1
        url=url.replace("'","").split("?")[0]
        urls.append(url)
        msIndex=origin_value.find("method:",endIndex)
        meIndex=origin_value.find("'",msIndex)
        meIndex=origin_value.find("'",meIndex+1)
        method=origin_value[msIndex+7:meIndex]
        method=method.replace(" ","").replace("\r","").replace("\n","").replace("\t","").replace("'","")
        methods.append(method)
        start=endIndex
    return urls,methods,js_methods

def get_post(odirectory,fdirectory,jmethod):
    if jmethod.find(".")!=-1:
        jmethod=jmethod.split(".")[-1]
    fd=os.listdir(fdirectory)
    od=os.listdir(odirectory)
    result=[]
    urls=[]
    methods=[]
    js_methods=[]
    for d in fd:
        url,method,js_method=parse_script_api(odirectory+"/"+d[0:d.find("script")]+".js",fdirectory+"/"+d)
        for m in range(len(method)):
            method_m=method[m]
            if method_m=="post":
                for jm in js_method:
                    
                    if jm==jmethod:
                        return js_method[m]
    
    
    
def parse_script_api_information(odirectory,fdirectory):
     fd=os.listdir(fdirectory)
     od=os.listdir(odirectory)
     result=[]
     urls=[]
     methods=[]
     js_methods=[]
     for d in fd:
         url,method,js_method=parse_script_api(odirectory+"/"+d[0:d.find("script")]+".js",fdirectory+"/"+d)
         urls+=url
         methods+=method
         js_methods+=js_method
     result=[urls,methods,js_methods]
     return result
         
    


