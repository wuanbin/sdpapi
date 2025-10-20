import json
import os
from parse_script_component import script_component
from parse_app import parse_app
from parse_script_api import parse_api
from parse_script_router import parse_script_router
from parsedata_template_router import parse_template_router
from parse_backend_result import parse_result
from parse_script_js_api_to_java_api import parse_script_api_information
from parse_script_js_api_to_java_api import get_post
from parse_script_router_component import parse_router_views
from parsedata_template_param_event import parse_template_param_event
from parse_front_relation import parse_front_realtion
from parsedata_template_param_from_router import parse_template_param_from_router
from parsedata_pass_data_component import parse_data_to_component


front_path="/src"
front_views_path="/src/views"
front_components_path="/src/components"
front_js_path="/src/api"
front_router_path="/src/router/router.js"
front_views_ast_path="/viewsoutput"
front_components_ast_path="/viewsoutput/components"
front_template_ast_path="/viewtemplate"
front_template_components_ast_path="/viewtemplate/components"
front_js_ast_path="/viewsoutput/api/"
front_router_ast_path="/viewsoutput/router/routerscript.txt"
components_dir="/components"
backend_result_file="backend_result.txt"
codeql_result="result.json"
api_api_file1="bfla-api-api-1.ql"
api_api_file2="bfla-api-api-2.ql"
api_html_file1="bfla-api-html-1.ql"
api_html_file2="bfla-api-html-2.ql"
html_api_file1="bfla-html-api-1.ql"
html_api_file2="bfla-html-api-2.ql"
router_api_file1="bfla-router-api-1.ql"
router_api_file2="bfla-router-api-2.ql"
router_api_query_file1="bfla-router-api-query-1.ql"
router_api_query_file2="bfla-router-api-query-2.ql"
html_router_file1="bfla-html-router-1.ql"
html_router_file2="bfla-html-router-2.ql"
api_router_file1="bfla-api-router-1.ql"
api_router_file2="bfla-api-router-2.ql"
result_file="front_result.txt"

def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path,encoding='utf-8',errors = 'ignore').read()
    return all_the_text

def write_file(file_path,content):
    with open(file_path, 'w',encoding='utf-8') as f:
        f.write(content)

def write_file_append(content):
    with open(result_file, 'a') as f:
        f.write(content)

def get_post_front(jmethod):
    return get_post(front_js_path,front_js_ast_path,jmethod)

def get_back_result():
    backend_result=parse_result(backend_result_file)
    return backend_result


def get_event_source(data):
    result=[]
    for key in data:
        result+=data[key]
    return list(set(result))

def union_dict(dict1,dict2,dict3):
    result={}
    for key in dict1:
        if key not in result:
            result[key]=dict1[key]
    for key in dict2:
        if key not in result:
            result[key]=dict2[key]
    for key in dict3:
        if key not in result:
            result[key]=dict3[key]
    return result
            


def parse_template(component_info,script_api_result,backend_result,readqltemplate,writeqlfile,cmd,resultfile):
    for key in component_info:
        component=component_info[key]
        api=component["api"]
        api_mapping=[]
        for a in api:
            am=a.split(".")[1]
            for sar in range(len(script_api_result[2])):
                if script_api_result[2][sar]==am:
                    mapping=script_api_result[0][sar]+":"+script_api_result[1][sar][0].upper()+script_api_result[1][sar][1:]+"Mapping"
                    api_mapping.append(mapping)
        component_info[key]["api_map"]=api_mapping

    for key in component_info:
        component=component_info[key]
        api_map=component["api_map"]
        api=component["api"]
        component["api_info"]=[] 
        for i in range(len(api_map)):
            producer=[]
            consumer=[]
            nocp=False
            am=api_map[i]
            if am in backend_result:
                bram=backend_result[am]
                if 'ckey' in bram:
                    ckey=bram['ckey']
                    for ck in ckey:
                        table=ck.split(",")[1]
                        column=ck.split(",")[2]
                        consumer.append([table,column])
                if 'pkey' in bram:
                    producer=bram['pkey']
                if 'ncp' in bram:
                    nocp=True
                temp=[producer,consumer,nocp]
                component["api_info"].append(temp)
            else:
                temp=[producer,consumer,None]
                component["api_info"].append(temp)
   
    for key in component_info:
        component=component_info[key]
        api_map=component["api_map"]
        api=component["api"]
        api_info=component["api_info"]
        producer_api=[]
        producer_table_column=[]
        consumer_api=[]
        consumer_table_column=[]
        nocp_api=[]
        key=key.replace(components_dir,"")
        print(key)
        for i in range(len(api_map)):
            apii=api[i]
            apiinfo=api_info[i]
            if len(apiinfo[0])!=0:
                producer_api.append(apii)
                producer_table_column.append(apiinfo[0])
            if len(apiinfo[1])!=0:
                consumer_api.append(apii)
                consumer_table_column.append(apiinfo[1])
            if apiinfo[2] is None or apiinfo[2]==True :
                nocp_api.append(apii)
        
        producer_consumer=[]
        api_router=[]
        api_template=[]
        views_consumer=[]
        views_router=[]
        admin_dict,user_dict,user_part_dict=parse_template_param_event(front_components_path+"/"+key,front_template_components_ast_path+"/"+key.split(".")[0]+"template.json",
                                       front_components_ast_path+"/"+key.split(".")[0]+"script.txt")
        
        
        all_dict=union_dict(admin_dict,user_dict,user_part_dict)
        print("all_dict:",all_dict)
        if len(producer_api)!=0:
            print(producer_api)
            parse_data_component=parse_data_to_component(front_template_components_ast_path+"/"+key.split(".")[0]+"template.json",front_components_ast_path+"/"+key.split(".")[0]+"script.txt",
                                    front_components_path+"/"+key)
            
            for pa in producer_api:
                sinkapi=pa.split(".")[-1]
                print("parse_data_component",parse_data_component)
                if len(parse_data_component)!=0:
                    for pdc in parse_data_component:
                        sink_var=pdc[1]
                        sink_template=pdc[0]
                        print(sinkapi,sink_var,sink_template,front_components_path+key)
                        api_html_template=readqltemplate.replace(api_api_file1,api_html_file1)
                        api_html_writefile=writeqlfile.replace(api_api_file2,api_html_file2)
                        origin_value=read_file_as_str(api_html_template)
                        origin_value=origin_value.replace("{path}",front_components_path+key)
                        origin_value=origin_value.replace("{api}",sinkapi)
                        origin_value=origin_value.replace("{method}",sink_var)
                        write_file(api_html_writefile,origin_value)
                        api_html_cmd=cmd.replace(api_api_file2,api_html_file2)
                        run_cmd_Popen_fileno(api_html_cmd)
                        print("cmd run end---------------------------------------------------------------")
                        print()
                        api_html_result_flag=parse_front_realtion(codeql_result)
                        print(api_html_result_flag)
                        if api_html_result_flag:
                            api_template.append([sinkapi,sink_template])

                
                for adkey in all_dict:
                    if all_dict[adkey][1]==False:
                        continue
                    event_method=adkey
                    sink_event=all_dict[adkey][0] 
                    print(key,"papi-html","producer api:",sinkapi,"to:",adkey,"method ",sink_event,"variable")
                    api_html_template=readqltemplate.replace(api_api_file1,api_html_file1)
                    api_html_writefile=writeqlfile.replace(api_api_file2,api_html_file2)
                    origin_value=read_file_as_str(api_html_template)
                    origin_value=origin_value.replace("{path}",front_components_path+key)
                    origin_value=origin_value.replace("{api}",sinkapi)
                    origin_value=origin_value.replace("{method}",sink_event)
                    write_file(api_html_writefile,origin_value)
                    api_html_cmd=cmd.replace(api_api_file2,api_html_file2)
                    run_cmd_Popen_fileno(api_html_cmd)
                    print("cmd run end---------------------------------------------------------------")
                    print()
                    api_html_result_flag=parse_front_realtion(codeql_result)
                    print(api_html_result_flag)
                    
                    if api_html_result_flag:
                        for ca in consumer_api:
                            csinkapi=ca.split(".")[-1]
                            print(key,"html-capi","producer api:",sinkapi,"consumer api:",csinkapi,adkey,"method ",sink_event,"variable")
  
                            html_api_template=readqltemplate.replace(api_api_file1,html_api_file1)
                            html_api_writefile=writeqlfile.replace(api_api_file2,html_api_file2)
                            origin_value=read_file_as_str(html_api_template)
                            origin_value=origin_value.replace("{path}",front_components_path+key)
                            origin_value=origin_value.replace("{api}",csinkapi)
                            origin_value=origin_value.replace("{method}",adkey) #这里的method是到的具体变量
                            write_file(html_api_writefile,origin_value)
                            html_api_cmd=cmd.replace(api_api_file2,html_api_file2)
                            run_cmd_Popen_fileno(html_api_cmd)
                            print("cmd run end---------------------------------------------------------------")
                            print()
                            html_api_result_flag=parse_front_realtion(codeql_result)
                            print(html_api_result_flag)
                            if html_api_result_flag:
                                producer_consumer.append([sinkapi,csinkapi])

                        print(key,"papi-router","producer api:",sinkapi,adkey,"method ",sink_event,"variable")        
                        html_router_template=readqltemplate.replace(api_api_file1,html_router_file1)
                        html_router_writefile=writeqlfile.replace(api_api_file2,html_router_file2)
                        origin_value=read_file_as_str(html_router_template)
                        origin_value=origin_value.replace("{path}",front_components_path+key)
                        origin_value=origin_value.replace("{method}",adkey)
                        write_file(html_router_writefile,origin_value)
                        html_router_cmd=cmd.replace(api_api_file2,html_router_file2)
                        run_cmd_Popen_fileno(html_router_cmd)
                        print("cmd run end---------------------------------------------------------------")
                        print()
                        html_router_result_flag=parse_front_realtion(codeql_result)
                        print(html_router_result_flag)
                        if html_router_result_flag:
                            api_router.append([sinkapi,adkey])
                            
                                
        for adkey in all_dict:
            if all_dict[adkey][2]==False:
                continue
            html_router_template=readqltemplate.replace(api_api_file1,html_router_file1)
            html_router_writefile=writeqlfile.replace(api_api_file2,html_router_file2)
            origin_value=read_file_as_str(html_router_template)
            origin_value=origin_value.replace("{path}",front_components_path+key)
            origin_value=origin_value.replace("{method}",adkey)
            write_file(html_router_writefile,origin_value)
            html_router_cmd=cmd.replace(api_api_file2,html_router_file2)
            run_cmd_Popen_fileno(html_router_cmd)
            print("cmd run end---------------------------------------------------------------")
            print()
            html_router_result_flag=parse_front_realtion(codeql_result)
            print(html_router_result_flag)
            if html_router_result_flag:
                views_router.append(adkey) 


            for ca in consumer_api:
                csinkapi=ca.split(".")[-1]
                print(csinkapi,adkey,key)
                html_api_template=readqltemplate.replace(api_api_file1,html_api_file1)
                html_api_writefile=writeqlfile.replace(api_api_file2,html_api_file2)
                origin_value=read_file_as_str(html_api_template)
                origin_value=origin_value.replace("{path}",front_components_path+key)
                origin_value=origin_value.replace("{api}",csinkapi)
                origin_value=origin_value.replace("{method}",adkey) #具体的event 的方法名字
                write_file(html_api_writefile,origin_value)
                html_api_cmd=cmd.replace(api_api_file2,html_api_file2)
                run_cmd_Popen_fileno(html_api_cmd)
                print("cmd run end---------------------------------------------------------------")
                print()
                html_api_result_flag=parse_front_realtion(codeql_result)
                print(html_api_result_flag)
                if html_api_result_flag:
                    views_consumer.append(csinkapi)

                        
                        
                        

        write_file_append("components:"+key[1:]+"\n")
        write_file_append("papi-capi\n")           
        write_file_append(str(producer_consumer))
        write_file_append("\n")
        write_file_append("views-router\n")
        write_file_append(str(views_router))
        write_file_append("\n")
        write_file_append("papi-router\n")
        write_file_append(str(api_router))
        write_file_append("\n")
        write_file_append("papi-template\n")
        write_file_append(str(api_template))
        write_file_append("\n")
        write_file_append("views_capi\n")
        write_file_append(str(views_consumer))
        write_file_append("\n") 
        
        print("++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++")
   


def run_cmd_Popen_fileno(cmd_string):
    import subprocess
     
    print('运行cmd指令：{}'.format(cmd_string))
    return subprocess.Popen(cmd_string, shell=True, stdout=None, stderr=None).wait()


def get_components_info():
    component_info={}
    backend_result=parse_result(backend_result_file)
    script_api_result=parse_script_api_information(front_js_path,front_js_ast_path)
    for d in os.listdir(front_components_path):
        path=front_components_ast_path+"/"+d.split(".")[0]+"script.txt"
        api=parse_api(front_components_path+"/"+d,path)
        router=parse_script_router(front_components_path+"/"+d,path)
        router_template=parse_template_router(front_components_path+"/"+d,front_template_components_ast_path+"/"+d.split(".")[0]+"template.json",path)

        component=script_component(path)
        component_info[components_dir+"/"+d]={"api":api,"component":component,"router":router,"template_router":router_template}

    for key in component_info:
        compo=component_info[key]
        api=compo["api"]
        api_mapping=[]
        for a in api:
            am=a.split(".")[1]
            for sar in range(len(script_api_result[2])):
                if script_api_result[2][sar]==am:
                    mapping=script_api_result[0][sar]+":"+script_api_result[1][sar][0].upper()+script_api_result[1][sar][1:]+"Mapping"
                    api_mapping.append(mapping)

        component_info[key]["api_map"]=api_mapping

    for key in component_info:
        
        compo=component_info[key]
        api_map=compo["api_map"]
        api=compo["api"]
        compo["api_info"]=[]
        compo['api_sql']=[]
        for i in range(len(api_map)):
            producer=[]
            consumer=[]
            nocp=False
            am=api_map[i]
            if am in backend_result:
                bram=backend_result[am]
                if 'ckey' in bram:
                    ckey=bram['ckey']
                    for ck in ckey:
                        table=ck.split(",")[1]
                        column=ck.split(",")[2]
                        consumer.append([table,column])

                if 'pkey' not in bram:
                    compo["api_sql"].append([])
                if 'pkey' in bram:
                    producer=bram['pkey']
                    
                    if bram['psql'] is not None:
                        compo["api_sql"].append(bram['psql'])
              
                if 'ncp' in bram:
                    nocp=True
                temp=[producer,consumer,nocp]
                compo["api_info"].append(temp)
                
            else:
                temp=[producer,consumer,None]
                compo["api_info"].append(temp)
                compo["api_sql"].append(None)

    
    return component_info

def get_views_info():
    views_info={}
    backend_result=parse_result(backend_result_file)
    script_api_result=parse_script_api_information(front_js_path,front_js_ast_path)
    for d in os.listdir(front_views_path):
        path=front_views_ast_path+"/"+d.split(".")[0]+"script.txt"
        
        api=parse_api(front_views_path+"/"+d,path)
        component=script_component(path)+parse_app()
        router=parse_script_router(front_views_path+"/"+d,path)
        router_template=parse_template_router(front_views_path+"/"+d,front_template_ast_path+"/"+d.split(".")[0]+"template.json",path)
        
        views_info[d]={"api":api,"component":component,"script_router":router,"template_router":router_template}

    for key in views_info:
        view=views_info[key]
        api=view["api"]
        api_mapping=[]
        for a in api:
            am=a.split(".")[1]
            for sar in range(len(script_api_result[2])):
                if script_api_result[2][sar]==am:
                    mapping=script_api_result[0][sar]+":"+script_api_result[1][sar][0].upper()+script_api_result[1][sar][1:]+"Mapping"
                    api_mapping.append(mapping)

        views_info[key]["api_map"]=api_mapping
            
    for key in views_info:
        
        view=views_info[key]
        api_map=view["api_map"]
        api=view["api"]
        view["api_info"]=[] 
        view["api_sql"]=[]
        for i in range(len(api_map)):
            producer=[]
            consumer=[]
            nocp=False
            am=api_map[i]
            if am in backend_result:
                bram=backend_result[am]
                print(am,bram)
                if 'ckey' in bram:
                    ckey=bram['ckey']
                    for ck in ckey:
                        table=ck.split(",")[1]
                        column=ck.split(",")[2]
                        consumer.append([table,column])
                if 'pkey' not in bram:
                    view["api_sql"].append([])
                    
                if 'pkey' in bram:
                    producer=bram['pkey']
                    if bram['psql'] is not None:
                        view["api_sql"].append(bram['psql'])
                if 'ncp' in bram:
                    nocp=True
                temp=[producer,consumer,nocp]
                view["api_info"].append(temp)
                
            else:
                temp=[producer,consumer,None]
                view["api_info"].append(temp)
                view["api_sql"].append(None)
    return views_info


def routers():
    routers=parse_router_views(front_router_ast_path,front_router_path)
    return routers

def parsefrontview(readqltemplate,writeqlfile,cmd,resultfile):
    if os.path.exists(result_file):
        os.remove(result_file)
    backend_result=parse_result(backend_result_file)
    script_api_result=parse_script_api_information(front_js_path,front_js_ast_path)
    print(script_api_result)
    print(backend_result)
    
    component_info={}
    component_router_info={}
    for d in os.listdir(front_components_path):
        path=front_components_ast_path+"/"+d.split(".")[0]+"script.txt"
        api=parse_api(front_components_path+"/"+d,path)
        router=parse_script_router(front_components_path+"/"+d,path)
        router_template=parse_template_router(front_components_path+"/"+d,front_template_components_ast_path+"/"+d.split(".")[0]+"template.json",path)

        component=script_component(path)
        component_info[components_dir+"/"+d]={"api":api,"component":component,"router":router,"template_router":router_template}
        
    
    parse_template(component_info,script_api_result,backend_result,readqltemplate,writeqlfile,cmd,resultfile)

    
    
    views_info={}
    for d in os.listdir(front_views_path):
        path=front_views_ast_path+"/"+d.split(".")[0]+"script.txt"
        
        api=parse_api(front_views_path+"/"+d,path)
        component=script_component(path)+parse_app()
        router=parse_script_router(front_views_path+"/"+d,path)
        router_template=parse_template_router(front_views_path+"/"+d,front_template_ast_path+"/"+d.split(".")[0]+"template.json",path)
        
        views_info[d]={"api":api,"component":component,"script_router":router,"template_router":router_template}


    print("views_info")
    print(views_info)
    print()
    print("++++++++++++++++++++++++++++++++++")
    
    
    for key in views_info:
        view=views_info[key]
        api=view["api"]
        api_mapping=[]
        for a in api:
            am=a.split(".")[1]
            for sar in range(len(script_api_result[2])):
                if script_api_result[2][sar]==am:
                    mapping=script_api_result[0][sar]+":"+script_api_result[1][sar][0].upper()+script_api_result[1][sar][1:]+"Mapping"
                    api_mapping.append(mapping)
                   
        views_info[key]["api_map"]=api_mapping
        
                    

    for key in views_info:
        
        view=views_info[key]
        api_map=view["api_map"]
        api=view["api"]
        view["api_info"]=[] 
        for i in range(len(api_map)):
            producer=[]
            consumer=[]
            nocp=False
            am=api_map[i]
            if am in backend_result:
                bram=backend_result[am]
                if 'ckey' in bram:
                    ckey=bram['ckey']
                    for ck in ckey:
                        table=ck.split(",")[1]
                        column=ck.split(",")[2]
                        consumer.append([table,column])
                if 'pkey' in bram:
                    producer=bram['pkey']
                if 'ncp' in bram:
                    nocp=True
                temp=[producer,consumer,nocp]
                view["api_info"].append(temp)
            else:
                temp=[producer,consumer,None]
                view["api_info"].append(temp)

    
    for key in views_info:
        view=views_info[key]
        api_map=view["api_map"]
        api=view["api"]
        api_info=view["api_info"]
        producer_api=[]
        producer_table_column=[]
        consumer_api=[]
        consumer_table_column=[]
        nocp_api=[]
        print(key)
        for i in range(len(api_map)):
            apii=api[i]
            apiinfo=api_info[i]
            if len(apiinfo[0])!=0:
                producer_api.append(apii)
                producer_table_column.append(apiinfo[0])
            if len(apiinfo[1])!=0:
                consumer_api.append(apii)
                consumer_table_column.append(apiinfo[1])
            if apiinfo[2] is None or apiinfo[2]==True :
                nocp_api.append(apii)

        producer_consumer=[]
        router_api=[]
        api_router=[]
        api_template=[]
        if len(producer_api)!=0:
            print(producer_api)

            parse_data_component=parse_data_to_component(front_template_ast_path+"/"+key.split(".")[0]+"template.json",front_views_ast_path+"/"+key.split(".")[0]+"script.txt",
                                    front_views_path+"/"+key)
            
            for pa in producer_api:
                sinkapi=pa.split(".")[-1]
                if len(parse_data_component)!=0:
                    for pdc in parse_data_component:
                        sink_var=pdc[1]
                        sink_template=pdc[0]
                        print("api-template",sinkapi,sink_var)
                        api_html_template=readqltemplate.replace(api_api_file1,api_html_file1)
                        api_html_writefile=writeqlfile.replace(api_api_file2,api_html_file2)
                        origin_value=read_file_as_str(api_html_template)
                        origin_value=origin_value.replace("{path}",front_views_path+"/"+key)
                        origin_value=origin_value.replace("{api}",sinkapi)
                        origin_value=origin_value.replace("{method}",sink_var)
                        write_file(api_html_writefile,origin_value)
                        api_html_cmd=cmd.replace(api_api_file2,api_html_file2)
                        run_cmd_Popen_fileno(api_html_cmd)
                        print("cmd run end---------------------------------------------------------------")
                        print()
                        api_html_result_flag=parse_front_realtion(codeql_result)
                        print(api_html_result_flag)
                        if api_html_result_flag:
                            api_template.append([sinkapi,sink_template])
                            
            admin_dict,user_dict,user_part_dict=parse_template_param_event(front_views_path+"/"+key,front_template_ast_path+"/"+key.split(".")[0]+"template.json",
                                       front_views_ast_path+"/"+key.split(".")[0]+"script.txt")
           
            all_dict=union_dict(admin_dict,user_dict,user_part_dict)
            print(all_dict) 
            
            for pa in producer_api:
                sinkapi=pa.split(".")[-1]

                
                for adkey in all_dict:
                    if all_dict[adkey][1]==False:
                        continue
                    event_method=adkey
                    sink_event=all_dict[adkey][0]  
                    print(key,"papi-html","producer api:",sinkapi,"to:",adkey,"method ",sink_event,"variable")
                    api_html_template=readqltemplate.replace(api_api_file1,api_html_file1)
                    api_html_writefile=writeqlfile.replace(api_api_file2,api_html_file2)
                    origin_value=read_file_as_str(api_html_template)
                    origin_value=origin_value.replace("{path}",front_views_path+"/"+key)
                    origin_value=origin_value.replace("{api}",sinkapi)
                    origin_value=origin_value.replace("{method}",sink_event)
                    write_file(api_html_writefile,origin_value)
                    api_html_cmd=cmd.replace(api_api_file2,api_html_file2)
                    run_cmd_Popen_fileno(api_html_cmd)
                    print("cmd run end---------------------------------------------------------------")
                    print()
                    api_html_result_flag=parse_front_realtion(codeql_result)
                    print(api_html_result_flag)
                    
                    if api_html_result_flag:
                        
                        for ca in consumer_api:
                            csinkapi=ca.split(".")[-1]
                            print(key,"html-capi","producer api:",sinkapi,"consumer api:",csinkapi,adkey,"method ",sink_event,"variable")
                            
                            html_api_template=readqltemplate.replace(api_api_file1,html_api_file1)
                            html_api_writefile=writeqlfile.replace(api_api_file2,html_api_file2)
                            origin_value=read_file_as_str(html_api_template)
                            origin_value=origin_value.replace("{path}",front_views_path+"/"+key)
                            origin_value=origin_value.replace("{api}",csinkapi)
                            origin_value=origin_value.replace("{method}",adkey) 
                            write_file(html_api_writefile,origin_value)
                            html_api_cmd=cmd.replace(api_api_file2,html_api_file2)
                            run_cmd_Popen_fileno(html_api_cmd)
                            print("cmd run end---------------------------------------------------------------")
                            print()
                            html_api_result_flag=parse_front_realtion(codeql_result)
                            print(html_api_result_flag)
                            if html_api_result_flag:
                                producer_consumer.append([sinkapi,csinkapi])
                                
                        html_router_template=readqltemplate.replace(api_api_file1,html_router_file1)
                        html_router_writefile=writeqlfile.replace(api_api_file2,html_router_file2)
                        origin_value=read_file_as_str(html_router_template)
                        origin_value=origin_value.replace("{path}",front_views_path+"/"+key)
                        origin_value=origin_value.replace("{method}",adkey)
                        write_file(html_router_writefile,origin_value)
                        html_router_cmd=cmd.replace(api_api_file2,html_router_file2)
                        run_cmd_Popen_fileno(html_router_cmd)
                        print("cmd run end---------------------------------------------------------------")
                        print()
                        html_router_result_flag=parse_front_realtion(codeql_result)
                        if html_router_result_flag:
                            api_router.append([sinkapi,adkey])  
                                            
                        
                        
        param=parse_template_param_from_router(front_template_ast_path+"/"+key.split(".")[0]+"template.json")
        
        if param is not None:
            for p in param:
                for ca in consumer_api:
                    csinkmethod=ca.split(".")[-1]
                    router_api_template=readqltemplate.replace(api_api_file1,router_api_file1)
                    router_api_writefile=writeqlfile.replace(api_api_file2,router_api_file2)
                    origin_value=read_file_as_str(router_api_template)
                    origin_value=origin_value.replace("{path}",front_views_path+"/"+key)
                    origin_value=origin_value.replace("{param}",p)
                    origin_value=origin_value.replace("{method}",csinkmethod)
                    write_file(router_api_writefile,origin_value)
                    router_api_cmd=cmd.replace(api_api_file2,router_api_file2)
                    run_cmd_Popen_fileno(router_api_cmd)
                    print("cmd run end---------------------------------------------------------------")
                    print()
                    router_api_result_flag=parse_front_realtion(codeql_result)
                    if router_api_result_flag:
                        router_api.append(ca)
              
        for ca in consumer_api:
            csinkmethod=ca.split(".")[-1]
            router_api_query_template=readqltemplate.replace(api_api_file1,router_api_query_file1)
            router_api_query_writefile=writeqlfile.replace(api_api_file2,router_api_query_file2)
            origin_value=read_file_as_str(router_api_query_template)
            origin_value=origin_value.replace("{path}",front_views_path+"/"+key)
            origin_value=origin_value.replace("{method}",csinkmethod)
            write_file(router_api_query_writefile,origin_value)
            router_api_query_cmd=cmd.replace(api_api_file2,router_api_query_file2)
            run_cmd_Popen_fileno(router_api_query_cmd)
            print("cmd run end---------------------------------------------------------------")
            print()
            router_api_query_result_flag=parse_front_realtion(codeql_result)
            if router_api_query_result_flag:
                router_api.append(ca)                                                                 
           
            
        
        write_file_append("views:"+key+"\n")
        write_file_append("papi-capi\n")
        write_file_append(str(producer_consumer))
        write_file_append("\n")
        write_file_append("router-capi\n")
        write_file_append(str(router_api))
        write_file_append("\n")
        write_file_append("papi-router\n")
        write_file_append(str(api_router))
        write_file_append("\n")
        write_file_append("papi-template\n")
        write_file_append(str(api_template))
        write_file_append("\n")
                    
              
        
        print("++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++")
            
            
    
    
        
    

if __name__ == "__main__":
    cmd="/CodeQL/database/blogvue /snippets/bfla-api-api-2.ql  --format=sarifv2.1.0 --output=/result.json --rerun"
    parsefrontview("/snippets/bfla-api-api-1.ql",
                           "/snippets/bfla-api-api-2.ql",cmd,
                           "result.json")
