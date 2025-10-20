import javalang
import os
from parse_backend_consumer import consumer
from parse_backend_producer import producer
from parse_backend_producer_no_para_method import find_method
import datetime

consumer_parameter_file1="bfla-para-api-dao-1.ql"
consumer_parameter_file2="bfla-para-api-dao-2.ql"
consumer_post_file1="bfla-service-noreturn-expr-no-parameter-1.ql"
consumer_post_file2="bfla-service-noreturn-expr-no-parameter-2.ql"
post_find_service_file1="bfla-api-post-return-method-0-parameter-1.ql"
post_find_service_file2="bfla-api-post-return-method-0-parameter-2.ql"
producer_parameter_file1="bfla-api-return-parameter-1.ql"
producer_parameter_file2="bfla-api-return-parameter-2.ql"
producer_expr_no_parameter_file1="bfla-api-return-expr-no-parameter-1.ql"
producer_expr_no_parameter_file2="bfla-api-return-expr-no-parameter-2.ql"
producer_return_method_0_parameter1="bfla-api-return-method-0-parameter-1.ql"
producer_return_method_0_parameter2="bfla-api-return-method-0-parameter-2.ql"
producer_service_return_expr_no_parameter1="bfla-service-return-expr-no-parameter-1.ql"
producer_service_return_expr_no_parameter2="bfla-service-return-expr-no-parameter-2.ql"
result_file="backend_result.txt"

def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path).read()
    return all_the_text

def write_file(file_path,content):
    with open(file_path, 'w') as f:
        f.write(content)

def write_file_append(content):
    with open(result_file, 'a') as f:
        f.write(content)

def remove_uri():
    return ['/user/login','/user/logout', '/user/register', '/user/sendMail', '/user/getMailSendState','/user/adminanduser']

def get_table_relation_key(table,column,table1,column1):
    find1=table+","+column
    find2=table1+","+column1
    tables_columns={
        }
    if find1 in tables_columns and tables_columns[find1]==find2:
        return True
    if find2 in tables_columns and tables_columns[find2]==find1:
        return True
    return False

def get_table_for_key(table,column):
    tables_columns={
        }
    if table not in tables_columns:
        return False
    if column in tables_columns[table]:
        return True
    else:
        return False


def get_table_key(table,column):
    tables_columns={
        }
    if column in tables_columns[table]:
        return True
    else:
        return False

def run_cmd_Popen_fileno(cmd_string):
    import subprocess
    return subprocess.Popen(cmd_string, shell=True, stdout=None, stderr=None).wait()



def get_file_method_information(file):
    try:
        fd = open(file, "r",encoding='utf-8')
        class_api_path=""
        tree = javalang.parse.parse(fd.read())
        class_anon=tree.children[2][0].annotations
        for ca in class_anon:
            if ca.name=="RequestMapping":
                class_api_path=ca.element.value[1:-1]
        methods=tree.types[0].methods
        api_uri=[]
        api_pos_uri=[]
        api_mapping=[]
        api_method=[]
        api_para=[]
        for m in methods:
            method_name=m.name
            api_method.append(method_name)
            
            manno=m.annotations
            for ma in manno:
                if ma.name.find("Mapping")!=-1:
                    api_mapping.append(ma.name)
                    if ma.element is None:
                        api_uri.append(class_api_path)
                    else:
                        api_uri.append(class_api_path+ma.element.value[1:-1])
            mpara=m.parameters
            api_para.append(len(mpara))

        fd.close()
        for api in api_uri:
            start=0
            i=0
            while True:
                sindex=api.find("{",start)
                if sindex==-1:
                    break
                eindex=api.find("}",sindex)
                api=api.replace("{"+api[sindex+1:eindex]+"}","{"+str(i)+"}")
                start=api.find("{"+str(i)+"}")+3
                i+=1
            api_pos_uri.append(api)
        return api_uri,api_pos_uri,api_mapping,api_method,api_para
    except Exception as e:
        print(e)
        return None

def read_write_ql_content(readqltemplate,controller,paraindex,methodname,mapping,writeqlfile):
    origin_value=read_file_as_str(readqltemplate)
    origin_value=origin_value.replace("{controller}",controller)
    origin_value=origin_value.replace("{paraindex}",paraindex)
    origin_value=origin_value.replace("{methodname}",methodname)
    origin_value=origin_value.replace("{mapping}",mapping)
    write_file(writeqlfile,origin_value)

    
def get_method_information(directory,readqltemplate,writeqlfile,cmd,resultfile):
    result=dict()
    consumers=[]
    if os.path.exists(result_file):
        os.remove(result_file)
    for d in os.listdir(directory):
        result[d]=get_file_method_information(directory+"/"+d)
        if result[d] is None:
            continue
        api_uri,api_pos_uri,api_mapping,api_method,api_para=result[d]
        
        
                   
        
        for j in range(len(api_para)):
            if api_uri[j] in remove_uri():
                continue
            producer_flag=False
            consumer_flag=False
            
            first_write_content=api_uri[j]+"$#$#"+api_pos_uri[j]+"$#$#"+api_mapping[j]+"\n"
            write_file_append(first_write_content)
            if api_mapping[j]=="GetMapping":
                pstarttime0=datetime.datetime.now()
                producer_key=[]
                producer_sqls=[]
                producer_method=[]
                producer_user_id_flag=[]
                producer_pre=[]
                arguments=[]
                produceself_flag=False
                statis_sql=None
                producer_self=False
                print("Producer check:",api_uri[j],api_para[j])

                if api_para[j]!=0:
                    for i in range(api_para[j]):

                        par_template=readqltemplate.replace(consumer_parameter_file1,producer_parameter_file1)
                        par_writefile=writeqlfile.replace(consumer_parameter_file2,producer_parameter_file2)
                        read_write_ql_content(par_template,d[0:d.find(".java")],str(i),api_method[j],api_mapping[j],par_writefile)
                        par_cmd=cmd.replace(consumer_parameter_file2,producer_parameter_file2)
                        run_cmd_Popen_fileno(par_cmd)
                        flows=producer()
                        for ff in flows:
                            if ff is None:
                                continue
                            if str(ff).split("####")[1].find("sql:")!=-1:
                                statis_sql= str(ff).split("####")[1][4:]
                                continue
                            if str(ff).split("####")[2]=="True":
                                producer_self=True
                                write_file_append("produce userself\n")
                            f=str(ff).split("####")[0]
                            if f=="None":
                                continue
                            sink=f.split("|")[2].split("$#")
                            producer_key.append(sink[3])
                            producer_sqls.append(sink[2])
                            producer_method.append(sink[4])
                            producer_user_id_flag.append(sink[5])
                            arguments.append(i)
                            if len(sink)>6:
                                producer_pre.append(sink[6])
                            else:
                                producer_pre.append(None)

                if True:
                    nopar_template=readqltemplate.replace(consumer_parameter_file1,producer_expr_no_parameter_file1)
                    nopar_writefile=writeqlfile.replace(consumer_parameter_file2,producer_expr_no_parameter_file2)
                    read_write_ql_content(nopar_template,d[0:d.find(".java")],str(-1),api_method[j],api_mapping[j],nopar_writefile)
                    no_par_cmd=cmd.replace(consumer_parameter_file2,producer_expr_no_parameter_file2)
                    run_cmd_Popen_fileno(no_par_cmd)
                    flows=producer()
                    for ff in flows:
                        if ff is None:
                            continue
                        if str(ff).split("####")[1].find("sql:")!=-1:
                            statis_sql= str(ff).split("####")[1][4:]
                            continue
                        if str(ff).split("####")[2]=="True":
                            producer_self=True
                            write_file_append("produce userself\n")
                        if f=="None":
                            continue
                        sink=f.split("|")[2].split("$#")
                        producer_key.append(sink[3])
                        producer_sqls.append(sink[2])
                        producer_method.append(sink[4])
                        producer_user_id_flag.append(sink[5])
                        arguments.append(None)
                        if len(sink)>6:
                            producer_pre.append(sink[6])
                        else:
                            producer_pre.append(None)

                    method0_template=readqltemplate.replace(consumer_parameter_file1,producer_return_method_0_parameter1)
                    method0_writefile=writeqlfile.replace(consumer_parameter_file2,producer_return_method_0_parameter2)
                    read_write_ql_content(method0_template,d[0:d.find(".java")],str(-1),api_method[j],api_mapping[j],method0_writefile)
                    method0_cmd=cmd.replace(consumer_parameter_file2,producer_return_method_0_parameter2)
                    run_cmd_Popen_fileno(method0_cmd)
                    find_methods=find_method()
                    for f in find_methods:
                        method0_con=f[0]
                        method0_name=f[1]
                        service_template=readqltemplate.replace(consumer_parameter_file1,producer_service_return_expr_no_parameter1)
                        service_writefile=writeqlfile.replace(consumer_parameter_file2,producer_service_return_expr_no_parameter2)
                        read_write_ql_content(service_template,method0_con,str(-1),method0_name,api_mapping[j],service_writefile)
                        service_cmd=cmd.replace(consumer_parameter_file2,producer_service_return_expr_no_parameter2)
                        run_cmd_Popen_fileno(service_cmd)
                        flows=producer()
                        for ff in flows:
                            if ff is None:
                                continue
                            if str(ff).split("####")[1].find("sql:")!=-1:
                                statis_sql= str(ff).split("####")[1][4:]
                                continue
                            if str(ff).split("####")[2]=="True":
                                producer_self=True
                                write_file_append("produce userself\n")
                            f=str(ff).split("####")[0]
                            if f=="None":
                                continue
                            sink=f.split("|")[2].split("$#")
                            producer_key.append(sink[3])
                            producer_sqls.append(sink[2])
                            producer_method.append(sink[4])
                            producer_user_id_flag.append(sink[5])
                            arguments.append(None)
                            if len(sink)>6:
                                producer_pre.append(sink[6])
                            else:
                                producer_pre.append(None)
                            
                producer_key_result=[]
                producer_sqls_result=[]
                producer_method_result=[]
                producer_user_id_flag_result=[]
                producer_pre_result=[]
                arguments_result=[]
                for k in range(len(producer_key)):
                    pkr_flag=False
                    for pkr in producer_key_result:
                        if pkr==producer_key[k]:
                            pkr_flag=True
                    if pkr_flag==False:
                        producer_key_result.append(producer_key[k])
                        producer_sqls_result.append(producer_sqls[k])
                        producer_method_result.append(producer_method[k])
                        producer_user_id_flag_result.append(producer_user_id_flag[k])
                        producer_pre_result.append(producer_pre[k])
                        arguments_result.append(arguments[k])
                
                if len(producer_key_result)!=0:
                    producer_flag=True
                #print("producer run end---------------------------------------------------------------:")
                print('*******************************************************************************')
                print(producer_flag)
                print()
                print(producer_key_result)
                print()
                print(producer_sqls_result)
                print()
                print(producer_method_result)
                print()
                print(producer_user_id_flag_result)
                print()
                print(producer_pre_result)
                print()
                producer_write_content=""
                if producer_flag:
                    producer_write_content+=str(producer_flag)+"\n"
                    producer_write_content+=str(producer_key_result)+"\n"
                    producer_write_content+=str(producer_sqls_result)+"\n"
                    producer_write_content+=str(producer_method_result)+"\n"
                    producer_write_content+=str(producer_user_id_flag_result)+"\n"
                    producer_write_content+=str(producer_pre_result)+"\n"
                    write_file_append(producer_write_content)
                else:
                    producer_write_content+=str(producer_flag)+"\n"
                    producer_write_content+=str(producer_sqls)+"\n" 
                    write_file_append(producer_write_content)
                if statis_sql:
                    write_file_append("statis_sql:"+statis_sql+"\n")
                    
                pendtime0=datetime.datetime.now()
                print((pendtime0-pstarttime0).seconds)
                print('*******************************************************************************')
                print()
                
            
            ap=api_para[j]
            if ap!=0:
                for i in range(ap):
                    cstarttime0=datetime.datetime.now()
                    print("Consumer check:",api_mapping[j],api_uri[j],api_para[j],i)
                    origin_value=read_file_as_str(readqltemplate)
                    origin_value=origin_value.replace("{controller}",d[0:d.find(".java")])
                    origin_value=origin_value.replace("{paraindex}",str(i))
                    origin_value=origin_value.replace("{methodname}",api_method[j])
                    origin_value=origin_value.replace("{mapping}",api_mapping[j])
                    write_file(writeqlfile,origin_value)
                    run_cmd_Popen_fileno(cmd)
                    flows=consumer()
                    consumer_flag_temp=None
                    print(flows)
                    print('++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')
                    consumer_self=False
                    for f in flows:
                        if f is None:
                            consumer_self=True
                            write_file_append("consumer userself\n")
                            continue
                        
                        source_mid_sink=f.split("|")
                        write_file_append(source_mid_sink[2]+"\n")
                        
                        if source_mid_sink[2]=="":
                            consumer_flag_temp=False
                        else:
                            sink_mid=source_mid_sink[1]
                            sinks=source_mid_sink[2].split("$#")
                            print("sinks:",sinks)
                            if sinks[1]=="SELECT" or sinks[1]=="DELETE":
                                table=sinks[2]
                                sink_column=sinks[3]
                                if table.strip()=="" or sink_column.strip()=="":
                                    consumer_flag_temp=False
                                else:
                                    consumer_flag_temp=get_table_key(table.strip(),sink_column.strip())
                                    if consumer_flag_temp:
                                        print(sinks[1],": parameter:",str(i),table,sink_column)
                                        write_file_append(sinks[1]+",parameter:"+str(i)+","+table+","+sink_column+"\n")
                                        #break
                           
                                    
                            elif sinks[1]=="UPDATE":
                                table=sinks[2]
                                wheres=sinks[5].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
                                for w in wheres:
                                    update_value=w.split("=")[1].strip()
                                    update_table=w.split("=")[0].strip().split(".")[0].strip()
                                    update_column=w.split("=")[0].strip().split(".")[1].strip()
                                    if update_value==sink_mid:
                                        consumer_flag_temp=get_table_key(update_table,update_column)
                                        if consumer_flag_temp:
                                            print(sinks[1],": parameter:",str(i),update_table,update_column)
                                            write_file_append(sinks[1]+",parameter:"+str(i)+","+update_table+","+update_column+"\n")
                                            break
                                if consumer_flag_temp:
                                    break
                                else:
                                    consumer_flag_temp=False
                                
                            elif sinks[1]=="INSERT":
                                
                                post_find_service_template=readqltemplate.replace(consumer_parameter_file1,post_find_service_file1)
                                post_find_service_writefile=writeqlfile.replace(consumer_parameter_file2,post_find_service_file2)
                                read_write_ql_content(post_find_service_template,d[0:d.find(".java")],str(-1),api_method[j],api_mapping[j],post_find_service_writefile)
                                method0_cmd=cmd.replace(consumer_parameter_file2,post_find_service_file2)
                              
                                run_cmd_Popen_fileno(method0_cmd)
                                find_methods=find_method()
                                for f in find_methods:
                                    method0_con=f[0]
                                    method0_name=f[1]
                                    consumer_post_template_1=readqltemplate.replace(consumer_parameter_file1,consumer_post_file1)
                                    consumer_post_template_2=writeqlfile.replace(consumer_parameter_file2,consumer_post_file2)
                                    read_write_ql_content(consumer_post_template_1,method0_con,str(-1),method0_name,api_mapping[j],consumer_post_template_2)
                                    consumer_post_cmd=cmd.replace(consumer_parameter_file2,consumer_post_file2)
                                    
                                    run_cmd_Popen_fileno(consumer_post_cmd)
                                    flows=consumer()
                                    for f in flows:
                                        if f is None:
                                            consumer_self=True
                                            write_file_append("consumer userself\n")
                                            continue

                                    
                                table=sinks[2]
                                fields=sinks[4].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
                                values=sinks[3].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
                                if fields[0]=="":
                                    for v in values:
                                        if v==sink_mid:
                                            consumer_flag_temp=get_table_key(table.strip(),sink_mid)
                                            if consumer_flag_temp:
                                                print(sinks[1],": parameter:",str(i),table,v)
                                                write_file_append(sinks[1]+",parameter:"+str(i)+","+table+","+v+"\n")
                                                break
                                    if consumer_flag_temp:
                                        break
                                else:
                                    pass

                    
                    cendtime0=datetime.datetime.now()
                    print((cendtime0-cstarttime0).seconds)
                    print('++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')
                   
                    if consumer_flag_temp:
                        consumer_flag=True
                        consumers.append([api_uri[j],api_pos_uri[j],api_mapping[j]])

                    print()
                
            if consumer_flag==False and producer_flag==False:
                print('--------------------------------------------------------------')
                print("no consumer no producer")
                print('--------------------------------------------------------------')
                print()
                write_file_append("no consumer no producer\n")
            print(api_uri[j],api_para[j],"Check END")
            print()
            print()
                       
    return result

if __name__ == "__main__":
    cmd="codeql database analyze CodeQL/database/blog-springboot CodeQL/ql/java/ql/examples/snippets/bfla-para-api-dao-2.ql  --format=sarifv2.1.0 --output=D:/论文/ql/result.json --rerun"
    get_method_information("src/main/java/com/zzx/controller",
                           "snippets/bfla-para-api-dao-1.ql",
                           "snippets/bfla-para-api-dao-2.ql",cmd,
                           "result.json")

