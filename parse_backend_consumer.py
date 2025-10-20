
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
source_path="blog-springboot\\"
source_dao_path="src/main/java/com/zzx/dao/"
relative_path="src/main/java/com/zzx/dao/"
mapper_path="src\\main\\resources\\mapper\\"   
userid_flag="jwtTokenUtil" 
jar_path="sql.jar"

def get_user_rela_table():
    tables=[]
    return tables

def get_table_column(table,column):
    tables_columns={
        }
    if column in tables_columns[table]:
        return True
    else:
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
            print("mapper:",mapper)
            print("sid:",sid)
            statement = mybatis_mapper2sql.get_child_statement(mapper,sid,reindent=True, strip_comments=True)
            print(statement)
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
    if texts[0].find(userid_flag)!=-1:
        return None                
    flag=False
    source="Source:"+texts[0].split(":")[0].strip()
    sinkmid=""
    sink=""
    print("texts:",texts)
    argumenttype=texts[0].split(":")[1].strip()
    for i in range(len(plines)):
        if texts[i].find("get")!=-1 and texts[i].find("...")!=-1 and flag==False:
            tleft=texts[i].split(":")[0].strip()
            tleft=tleft[3].lower()+tleft[4:tleft.find("(")]
            source=source+" "+tleft
            if i!=len(startlines)-1 and startlines[i]==startlines[i+1]:
                continue
            flag=True
        if  i==len(plines)-1:
            method=message
            if texts[-1].find(method)==-1:
                method=message
                if texts[-1].find("[")!=-1:
                    sinkmid=texts[-1].split(":")[1].split("[")[1][0:-1].replace(" ","")
                else:
                    sinkmid=texts[-1].split(":")[0].replace(" ","")
            elif len(texts)>=2:
                if texts[-2].find("[")!=-1:
                    sinkmid=texts[-2].split(":")[1].split("[")[1][0:-1].replace(" ","")
                else:
                    sinkmid=texts[-2].split(":")[0].replace(" ","")
            mapsqlpro=texts[i-1].split(":")[0].strip() 
            java_mapper_mapping=get_mapper_mapping_information(mapper_path)
            for key in java_mapper_mapping:
                if mapper.replace("/",".").find(java_mapper_mapping[key])!=-1:
                    mapper=key
            if method.find(",")!=-1:
                method=method.split(",")[1]
            state,state_sql,dataiu=analysis_dao(mapper,method,sinkmid)
            sql_parse_data=query_by_java_jar(state_sql.replace("\n"," ").replace("\r","").replace("\t",""))
            stype=""
            where=""
            field=""
            tables=""
            mapsqlcolumn=""
            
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
            if stype=="SELECT" or stype=="DELETE":
                findtable=""
                for w in wheres:
                    if w.find("=")!=-1 and w.split("=")[1].strip()==mapsqlpro:
                        mapsqlcolumn=w.split("=")[0].split(".")[1].strip()
                        findtable=w.split("=")[0].split(".")[0].strip()
                    elif w.find("IN")!=-1 and w.split("IN")[1].strip()==mapsqlpro:
                        mapsqlcolumn=w.split("IN")[0].split(".")[1].strip()
                        findtable=w.split("IN")[0].split(".")[0].strip()
                if findtable=="UNKNOWN":
                    for t in tables:
                        finflag=get_table_column(t.replace(" ",""),mapsqlcolumn)
                        if finflag:
                            findtable=t
                if findtable=="":
                    findtable=tables[0]
                sink="SQLSink:$#"+stype+"$#"+findtable+"$#"+mapsqlcolumn+"$#"+str(wheres)
            if stype=="INSERT" :
                sink="SQLSink:$#"+stype+"$#"+tables[0]+"$#"+str(dataiu)+"$#"+str(fields)+"$#"+str(wheres)
            if stype=="UPDATE":
                sink="SQLSink:$#"+stype+"$#"+tables[0]+"$#"+str(dataiu)+"$#"+str(fields)+"$#"+str(wheres)
            
    return source+"|"+sinkmid+"|"+sink
    

def consumer():
    argument=""
    analy_dict=json.loads(s=read_file_as_str(file_path))
    results=analy_dict['runs'][0]['results']
    flows=[]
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
                mapper_dir_methods=get_method_information(source_dao_path)
                sub_index=-1
                for t in range(len(texts)):
                    for key in mapper_dir_methods:
                        mapper_methods=mapper_dir_methods[key]
                        if mapper_methods is None:
                            continue
                        for mm in mapper_methods:
                            if texts[t].find(mm)!=-1:
                                sub_index=t
                                message=mm
                                mapper=relative_path+key
                                break
                        if sub_index!=-1:
                            break
                    if sub_index!=-1:
                            break
                if sub_index!=-1:
                    plines=plines[0:sub_index+1]
                    texts=texts[0:sub_index+1]
                    uris=uris[0:sub_index+1]
                print("-------------------------------------")    
                print(plines)
                print(texts)
                print(uris)
                print(mapper)
                print("+++++++++++++++++++++++++++++++++++++")
                
                flow=analysis(plines,texts,uris,startlines,mapper,message)
                if flow is not None or flow is None:
                    flows.append(flow)
    return list(set(flows))



