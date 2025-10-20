1.Introduce

	SDPAPI, 

	Its function mainly includes three aspects: 
		1). P-API and C-API identification 
		2). P-API and C-API correlation 
		3). SDP-L1 and SDP-L2 generation

2.Dependence

	Python3.9,JDK11,NPM(Node Package Manager),CodeQL(https://codeql.github.com/)

3.Preparation Work

	1).First, use the CodeQL tool to generate a database of front-end and back-end code. See documents ( https://codeql.github.com/docs/) )
	2).Secondly, NPM is used to generate AST files of script and template of views, components, router, app and API in front-end code.
	
4.File Introduction

	1). codeql folder is divided into two categories. One is backend, which is used for data flow tracking of back-end code. One is front, which is used for data flow tracking of front-end code. 
	2). py file, by calling the codeql file to achieve data flow tracking and analysis, the core is three files. 
		parse_backend.py : Parse back-end code and identify P-API and C-API 
		parse_front.py : Parse front-end code and associate P-API and C-API 
		msg_create.py : MSG intervals for generating C-API 
	3). sqlparse folder, jar for parsing SQL statements
		
5.Configuration Before Running, Take blog project (https://github.com/MQPearth/Blog) as an example.

	1).parse_backend.py configuration
	
		1.1 remove_uri method add all APIs that do not need to be scanned, such as login, exit, administrator rights APIs. 
		1.2 The get_table_relation_key method configures the primary and foreign key relationships between tables, such as:'blog_tag, blog_id':'blog, blog_id', the blog_id foreign key representing the blog_tag table maps to the blog_id primary key of the blog table. 
		1.3 The get_table_for_key method configures the foreign keys of each table, for example: 'blog': ['user_id'], which represents the user_id in the blog table is a foreign key.
		1.4 The get_table_key method configures the primary and foreign keys of each table, such as: 'blog': ['blog_id', 'user_id'], representing the blog_id and user_id in the blog table as the primary and foreign keys. 
		1.5 Modify cmd value in main method 
			cmd = ' codeql database analyze ( codeql compile back-end code databse path ) ( codeql file path )/bola-para-api-dao-2.ql -format=sarifv2.1.0 -output = ( Output result path )/result.json -rerun '
		1.6 Modify the get_method_information parameter in the main method 
			get_method_information('the path of the back-end source code API', 
			'(codeql back-end database file path)/bola-para-api-dao-1.ql',
			'(codeql back-end database file path)/bola-para-api-dao-2.ql', cmd,
			'/result.json' )
						   
    2).parse_front.py configuration
	
		2.1 Path configuration 
			front_path = ' front-end source code src path ' 
			front_views_path = ' front source views path' 
			front_components_path = ' front source components path' 
			front_js_path = ' front-end source code API path ' 
			front_router_path = ' router path / router.js ' 
			front_views_ast_path = ' AST path of front source views' 
			front_components_ast_path = ' AST path of front-end source components' 
			front_template_ast_path = ' AST path of front-end source code template ' 
			front_template_components_ast_path = ' front source components template
			
		2.2 Modify the cmd value in the main method 
			cmd = ' codeql database analyze ( codeql compile front-end code databse path ) ( codeql file path )/bola-api-api-2.ql -format=sarifv2.1.0 -output = ( Output result path )/result.json -rerun '
			
		2.3 Modify the parsefrontview parameter in the main method 
			parsefrontview( ' (codeql front-end file_path)/bola-api-api-1.ql',
			'(codeql front-end file_path)/bola-api-api-2.ql ', cmd,
			'/result.json')
						   
	3).parse_app.py configuratio
	
		Modify file _ path to the AST output file of the script of the app file
		
	4).parse_backend_consumer.py configuration
	
		4.1 Path configuration 
			file_path = ' ( CodeQL output result path ) / result.json ' 
			source_path = ' back-end source code path ' 
			source_dao _ path = ' back-end source code dao layer path' 
			relative_path = ' relative path of back-end source code DAO layer ' 
			mapper_path = ' back-end source code mapper path ' 
			userid_flag = ' user authentication identifier ' 
			jar_path = ' sql parsed jar file path '

		4.2 The get_table_column method configures all fields owned by each table in the form of table : [columns]
		
	5).parse_backend_producer.py configuration
	
		5.1 Path configuration, other is consistent with parse_backend_consumer.py 
			userdao_flag= ' dao layer flag to obtain user information ' 
		5.2 The get_table_column method configures all fields of each table in the form of table: [columns]. 
		5.3 The get_table_primary method configures the primary foreign key owned by each table. 
		5.4 The get_table_primary _ key method configures the primary key owned by each table. 
		5.5 The check_where_select method configures the primary key corresponding to each table foreign key.

	6).parse_backend_producer_no_para_method.py configuration	
	
		file_path="(codeql Output result path )/result.json"
		
	7).parse_template_param_event.py configuration
	
		Configure the event keywords in the page, function=["@click","@close"]
		
6.Run

	1). First run parse_backend.py to wait for the running results, and finally output backend_result.txt, including what resource IDs are produced or consumed by each API, corresponding SQL statements, dependencies, etc. 
 
	2). Run parse_front.py to wait for the results, and finally output front_result.txt, including the relationship between APIs in each page. 
 
	3). Run msg_create.py to wait for the results, and finally output sql.txt, including MSG intervals of each C-API.
