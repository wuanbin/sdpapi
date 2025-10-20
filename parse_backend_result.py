
import os

def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + ' does not exist')
    all_the_text = open(file_path,encoding='utf-8').read()
    return all_the_text


def parse_result(result_file):
    result = read_file_as_str(result_file).split('\n')
    flag = False
    i = 0
    api_result = { }
    while i < len(result):
        r = result[i]
        if r.find('$#$#/') != -1:
            flag = True
            temp = []
            j = i + 1
            while j < len(result) and result[j].find('$#$#/') == -1:
                j += 1

            ptrue_flag=False
            ptrue_index=-1
            for k in range(i, j):
                if result[k]=="True":
                    ptrue_flag=True
                    ptrue_index=k+1-i   
                temp.append(result[k])
            #print(ptrue_index)
                
            uri_info = temp[0].split('$#$#')
            api_uri = uri_info[0]
            api_pos_uri = uri_info[1]
            api_mapping = uri_info[2]
            producer_flag = False
            consumer_flag = True
            producer_key = []
            api_result[api_pos_uri + ':' + api_mapping] = { }
            api_result[api_pos_uri + ':' + api_mapping]['uri'] = api_uri
            api_result[api_pos_uri + ':' + api_mapping]['INSERT']=set()
            api_result[api_pos_uri + ':' + api_mapping]['UPDATE']=set()
            api_result[api_pos_uri + ':' + api_mapping]['DELETE']=set()
            api_result[api_pos_uri + ':' + api_mapping]['SELECT']=set()
            
            if api_mapping == 'GetMapping' and ptrue_flag:
                producer_flag = True
                ptemp = temp[ptrue_index].replace(' ', '').split('",')
                producer_key = []
                producer_sql_temp=temp[ptrue_index+1].split('",')
                producer_sql=[]
                for p in producer_sql_temp:
                    p = p.replace('[', '').replace(']', '').replace('"', '')
                    producer_sql.append(p)
                
                    
                for p in ptemp:
                    p = p.replace(' ', '').replace('[', '').replace(']', '').replace('"', '')
                    p_result = p.split(',')
                    w = 0
                    pmid = []
                    while w < len(p_result):
                        pmid.append([
                            p_result[w].replace("'", ''),
                            p_result[w + 1].replace("'", '')])
                        w = w + 2
                        
                    producer_key.append(pmid)
                api_result[api_pos_uri + ':' + api_mapping]['pkey'] = producer_key
                if "psql" in api_result[api_pos_uri + ':' + api_mapping]:
                    api_result[api_pos_uri + ':' + api_mapping]['psql']+=producer_sql
                else:
                    api_result[api_pos_uri + ':' + api_mapping]['psql']=producer_sql
            
            
        consumer_key = []
        for t in temp:
            if t == 'no consumer no producer':
                api_result[api_pos_uri + ':' + api_mapping]['ncp'] = True
            if t.find('parameter:') != -1:
                consumer_key.append(t.split(':')[1])
                if len(consumer_key) != 0:
                    api_result[api_pos_uri + ':' + api_mapping]['ckey'] = consumer_key

                    
        for tt in range(len(temp)):
            t=temp[tt]
            if t.find("SQLSink:")!=-1:
                sqlsink_t=t.split("$#")
                sql_type=sqlsink_t[1]
                sql_table=sqlsink_t[2]
                if sql_table.strip()!="" and sql_table.strip()!="UNKNOWN":
                    if "ckey" in api_result[api_pos_uri + ':' + api_mapping]:
                        ckey_list=api_result[api_pos_uri + ':' + api_mapping]["ckey"]
                        ckey_flag=False
                        for cl in ckey_list:
                            if cl.split(",")[1]==sql_table:
                                ckey_flag=True
                        if ckey_flag:
                            api_result[api_pos_uri + ':' + api_mapping][sql_type].add(sql_table+",wait")
                        elif len(sqlsink_t[-1])==0:
                            api_result[api_pos_uri + ':' + api_mapping][sql_type].add(sql_table+",all")
                        elif (tt+1)<len(temp) and temp[tt+1]=="consumer userself":
                            api_result[api_pos_uri + ':' + api_mapping][sql_type].add(sql_table+",userself")
                        else:
                            api_result[api_pos_uri + ':' + api_mapping][sql_type].add(sql_table+",part")
                    elif (tt+1)<len(temp) and temp[tt+1]=="consumer userself":
                        api_result[api_pos_uri + ':' + api_mapping][sql_type].add(sql_table+",userself")
                    elif sql_type=="INSERT":
                        api_result[api_pos_uri + ':' + api_mapping][sql_type].add(sql_table+",all")
                        
        produce_userself_flag=False
        produce_flag_1=False
        for tt in range(len(temp)):
            t=temp[tt]
            if t=="True":
                produce_flag_1=True
                continue
            if t=="produce userself":
                produce_userself_flag=True
                break
        if produce_userself_flag:
            for tt in range(len(temp)):
                t=temp[tt]
                if "pkey" in api_result[api_pos_uri + ':' + api_mapping]:
                    pr1=api_result[api_pos_uri + ':' + api_mapping]["pkey"]
                    for p in pr1:
                        for pp in p:
                            api_result[api_pos_uri + ':' + api_mapping]["SELECT"].add(pp[0]+",userself")
        if produce_flag_1==True and produce_userself_flag==False:
            sqlsink_flag=False
            for tt in range(len(temp)):
                t=temp[tt]
                if t.find("SQLSink:")!=-1:
                    sqlsink_flag=True
                    sqlsink_t=t.split("$#")
                    sql_type=sqlsink_t[1]
                    sql_table=sqlsink_t[2]
                    wheres=sqlsink_t[-1].replace("'","").replace(" ","")[1:-1].split(",")
                    wheres_new=[]
                    for w in wheres:
                        if w.find("LIKE")==-1 and w.find("UNKNOWN")==-1 and w.strip()!="":
                            wheres_new.append(w)
                    if len(wheres_new)==0:
                        if (sql_table+",wait") not in api_result[api_pos_uri + ':' + api_mapping]["SELECT"]:
                            api_result[api_pos_uri + ':' + api_mapping]["SELECT"].add(sql_table+",all")
                    else:
                        for w in wheres_new:
                            w_table=w.split(".")[0]
                            if (w_table+",wait") not in api_result[api_pos_uri + ':' + api_mapping]["SELECT"]:
                                api_result[api_pos_uri + ':' + api_mapping]["SELECT"].add(w_table+",part")
            if sqlsink_flag==False:
                pkey=api_result[api_pos_uri + ':' + api_mapping]["pkey"]
                for p in pkey:
                    for pp in p:
                        api_result[api_pos_uri + ':' + api_mapping]["SELECT"].add(pp[0]+",all")
        

        npc_true=False
        statis_sql_flag=False
        if "ncp" in api_result[api_pos_uri + ':' + api_mapping] and api_result[api_pos_uri + ':' + api_mapping]["ncp"] :
            npc_true=True
        CRUD_flag=False
        if len(api_result[api_pos_uri + ':' + api_mapping]["SELECT"])==0 and len(api_result[api_pos_uri + ':' + api_mapping]["INSERT"])==0 and len(api_result[api_pos_uri + ':' + api_mapping]["UPDATE"])==0 and len(api_result[api_pos_uri + ':' + api_mapping]["DELETE"])==0:
            for tt in range(len(temp)):
                t=temp[tt]
                if t.find("statis_sql:")!=-1:
                    t=t.lower()
                    statis_table=t[t.find("from ")+5:]
                    statis_table=statis_table[0:statis_table.find(" ")]
                    api_result[api_pos_uri + ':' + api_mapping]["SELECT"].add(statis_table+",part")
           
                            
                    
                
                
        i = j
        
    return api_result

