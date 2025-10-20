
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
import operator
from parse_mapper_xml import get_mapper_mapping_information
from parse_java_mapper_ast import get_method_information



file_path="result.json"
source_path="blog-springboot\\"
source_dao_path="src/main/java/com/zzx/dao/"
relative_path="src/main/java/com/zzx/dao/"
mapper_path="blog-springboot\\src\\main\\resources\\mapper\\"   
userid_flag="jwtTokenUtil"
userdao_flag="findUserByName"
jar_path="sql.jar"

def get_mapper_fun(method):
    result=get_method_information(source_dao_path)
    for key in result:
        if result[key] is None:
            continue
        if method in result[key]:
            return True
    return False

def get_table_column(table,column):
    tables_columns={
        }
    if column in tables_columns[table]:
        return True
    else:
        return False

def get_table_primary(table,column):
    tables_columns={
        }
    if table not in tables_columns:
        return False
    if column in tables_columns[table]:
        return True
    else:
        return False


def get_table_primary_key(table):
    tables_columns={
        }
    return tables_columns[table][0]

   



def check_where_select(wheres,key,tables):
    tables_columns={
        }
    result=[]
    f_table=key[0]
    f_column=key[1]
    for i in range(len(wheres)):
        w=wheres[i]
        if w.find("UNKNOWN")!=-1:
            column=w.split("=")[0].strip().split(".")[1]
            for t in tables:
                t=t.strip()
                if get_table_column(t,column):
                    wheres[i]=t+"."+column+"="+w.split("=")[1]

    for w in wheres:
        w=w.replace(" ","")
        if w.find("=")==-1:
            continue
        if w.split("=")[1].strip()=="":
            continue
        else:
            table=w.split("=")[0].split('.')[0]
            column=w.split("=")[0].split('.')[1]
            map_table=None
            map_column=None
            for key in tables_columns:
                if table==key:
                    temp=tables_columns[key]
                    if column in temp:
                        map_table=temp[column][0]
                        map_column=temp[column][1]
                    
            if table==f_table and column==f_column:
                return True
            if map_table is not None and map_table==f_table and map_column==f_column:
                return True
            find_list=[table,column]
            for key in tables_columns:
                temp=tables_columns[key]
                for tkey in temp:
                    if operator.eq(find_list,temp[tkey]):
                        if key==f_table and tkey==f_column:
                            return True
            
    return False

def query_by_java_jar(param):
    param=param.replace(">","&gt;")
    param=param.replace("<","&lt;")
    execute = "java -jar {} {}".format(jar_path, param)
    output = subprocess.Popen(execute, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    res = output.stdout.readlines()
    return res


def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path).read()
    return all_the_text


        

def find_dao_sql(f,sid):
    of=open(f)
    lines=of.readlines()
    of.close()
    data=[]
    flag=False
    findflag=""
    foreachflag=False
    collection=""
    for i in range(len(lines)):
        if lines[i].find(sid)!=-1:
            flag=True
            findflag=lines[i].strip()[1:lines[i].strip().find(" ")]
            continue
        if flag==True and lines[i].find("</"+findflag+">")!=-1:
            break
        elif flag==True and lines[i].find("</"+findflag+">")==-1:
            if re.search("#{\S+}",lines[i]):
                allfind=re.findall("#{\S[^,\s]+}",lines[i])
                for af in allfind:
                    if foreachflag:
                        data.append(collection)
                    elif af.find(",")!=-1:
                        data.append(af[2:af.find(",")])
                    else:
                        data.append(af[2:-1])
            if re.search("<foreach",lines[i]):
                foreachflag=True
                collection=lines[i][lines[i].find("collection=\"")+12:lines[i].find("\"",lines[i].find("collection=\"")+12)]
            if re.search("</foreach",lines[i]):
                foreachflag=False
    
    return data
            
    

def analysis_dao(dao,sid,sinkmid):
    files = [os.path.join(mapper_path, file) for file in os.listdir(mapper_path)]
    for f in files:
        if f.lower().find("\\"+dao.lower())!=-1:
            mapper, xml_raw_text = mybatis_mapper2sql.create_mapper(xml=f)
            statement = mybatis_mapper2sql.get_child_statement(mapper,sid,reindent=True, strip_comments=True)
            data=find_dao_sql(f,sid)
            if len(data)==1:
                data[0]=sinkmid
            statement=statement.replace("\n"," ")
            statement = re.sub(r"\s+", " ", statement)
            statement=statement.replace("? , ?","?").split(";")[0]
            statement_sql=statement
            datan = [i for i in data]
            while statement_sql.find("?")!=-1 and len(data)!=0:
                statement_sql=statement_sql.replace("?","'"+data[0]+"'",1)
                data.pop(0)
            return statement,statement_sql,datan
            


def analysis(plines,texts,uris,startlines,mapper,message):

    self_user_id=False
    if plines[0].find(userid_flag)!=-1:
        self_user_id=True
    source="Source:"+texts[0].split(":")[0].strip()
    sinkmid=""
    sink=""
    pre=""
    argumenttype=texts[0].split(":")[1].strip()
    for i in range(len(plines)):
        
        if texts[i].find("(...)")!=-1:
            method_temp=texts[i].split("(...)")[0].strip() 
            if get_mapper_fun(method_temp):
                pre=texts[i].split("(...)")[0].strip() 
                if self_user_id and userdao_flag!="" and pre==userdao_flag:
                        pre=""      
        if  i==len(plines)-1:
            method=message
            if texts[-1].find(method)==-1:
                method=message
                if texts[-1].find("[")!=-1:
                    sinkmid=texts[-1].split(":")[1].split("[")[1][0:-1].replace(" ","")
                else:
                    sinkmid=texts[-1].split(":")[0].replace(" ","")
            else:
                if texts[-2].find("[")!=-1:
                    sinkmid=texts[-2].split(":")[1].split("[")[1][0:-1].replace(" ","")
                else:
                    sinkmid=texts[-2].split(":")[0].replace(" ","")
            mapsqlpro=texts[i-1].split(":")[0].strip()
            java_mapper_mapping=get_mapper_mapping_information(mapper_path)
            for key in java_mapper_mapping:
                if mapper.replace("/",".").find(java_mapper_mapping[key])!=-1:
                    mapper=key
            state,state_sql,dataiu=analysis_dao(mapper,method,sinkmid)
            state_sql=state_sql.replace("\n"," ").replace("\r","").replace("\t","")
            sql_parse_data=query_by_java_jar(state_sql)
            stype=""
            where=""
            field=""
            tables=""
            mapsqlcolumn=""
            if self_user_id and userdao_flag!="" and message==userdao_flag:
                return "None####None####"+str(self_user_id)
            for spd in sql_parse_data:
                spdd=spd.decode().replace("\r\n","").split("\t")
                if spdd[0]=="type":
                    stype=spdd[1]
                if spdd[0]=="where":
                    wheres=spdd[1][1:-1].split(",")  
                if spdd[0]=="field":
                    fields=spdd[1][1:-1].split(",")
                if spdd[0]=="tables":
                    tables=spdd[1][1:-1].split(",")
            producer_key=[]
            if stype=="SELECT":
                
                for f in fields:
                    if f=="":
                        continue
                    if f.find("UNKNOWN")!=-1:
                        column=f.split(".")[1].strip()
                        for t in tables:
                            if get_table_primary(t,column) and check_where_select(wheres,[t,column],tables)==False:
                                producer_key.append([t,column])    
                    else:
                        t=f.split(".")[0].strip()
                        column=f.split(".")[1].strip()
                        if get_table_primary(t,column) and check_where_select(wheres,[t,column],tables)==False:
                            producer_key.append([t,column])
                if len(producer_key)==0:
                    return "None####sql:"+state_sql+"####"+str(self_user_id)
                if pre=="" or pre==method:
                    sink="SQLSink:$#"+stype+"$#"+state_sql+"$#"+str(producer_key)+"$#"+method+"$#"+str(self_user_id)
                else:
                    sink="SQLSink:$#"+stype+"$#"+state_sql+"$#"+str(producer_key)+"$#"+method+"$#"+pre+"$#"+str(self_user_id)
            else:
                return "None####None####"+str(self_user_id)
    return source+"|"+sinkmid+"|"+sink+"####"+"None####"+str(self_user_id)
    

def producer():
    argument=""
    analy_dict=json.loads(s=read_file_as_str(file_path))
    results=analy_dict['runs'][0]['results']
    flows=[]
    parse_result=[]
    for i in range(len(results)):
        result=results[i]
        codeFlows=result['codeFlows']
        messages=result['message']['text'].split("\n")
        mapper=result['locations'][0]["physicalLocation"]["artifactLocation"]["uri"]
        
        for c in range(len(codeFlows)):
            threadFlows=codeFlows[c]['threadFlows']
            if c<len(messages):
                message=messages[c]
            else:
                message=messages[-1]
            for t in range(len(threadFlows)):
                if message in parse_result:
                    break
                parse_result.append(message)
                locations=threadFlows[t]['locations']
                uris=[]
                plines=[]
                startlines=[]
                texts=[]
                
                for l in range(len(locations)):
                    location=locations[l]['location']
                    
                    uri=location['physicalLocation']['artifactLocation']['uri']
                    startLine=location['physicalLocation']['region']['startLine']
                    startColumn=location['physicalLocation']['region']['startColumn']
                    endColumn=location['physicalLocation']['region']['endColumn']
                    text=location['message']['text']
                    line = linecache.getline(source_path+uri, startLine)
                    if argument=="":
                        argument=text.split(":")[0].strip()
                    
                    precise_line=line[startColumn-1:endColumn-1]
                    plines.append(precise_line)
                    texts.append(text)
                    uris.append(uri)
                    startlines.append(startLine)
                mapper=relative_path+message.split(",")[0]
                message=message.split(",")[1]
            
                print("plines:",plines)
                print("texts:",texts)
                print("uris:",uris)
                print("mapper:",mapper)
                print("message:",message)
                print("+++++++++++++++++++++++++++++++++++++")
                
                flow=analysis(plines,texts,uris,startlines,mapper,message)
                print(flow)
                print("+++++++++++++++++++++++++++++++++++++")
                if flow is not None:
                    if len(flows)!=0 and flow==flows[-1]:
                        pass        
                    else:
                        flows.append(flow)          

    return list(set(flows))


