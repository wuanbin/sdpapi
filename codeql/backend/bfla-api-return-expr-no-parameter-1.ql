/**
 * @kind path-problem
 * @id 2
 */


 import java
 import semmle.code.java.dataflow.FlowSources
 import semmle.code.java.dataflow.TaintTracking

 
 
 
 module  ParReturnConfig implements  DataFlow::ConfigSig {
 
    predicate isSource(DataFlow::Node source) {
         exists(Method m,AnnotationType annotp,Annotation anno,Expr e,Parameter p| 
            m.getFile().toString().matches("%{controller}")
            and m.getName()="{methodname}"
            and anno=m.getAnAnnotation() 
            and anno.getType() = annotp
            and annotp.getName()="{mapping}"
            and p=m.getAParameter()
            and e.getAnEnclosingStmt()=m.getBody().getAChild()
            and source.asExpr()=e.getParent*()
            and e.toString()!=p.toString()
            )
     }

 
     predicate isSink(DataFlow::Node sink) {
        exists(Method m,AnnotationType annotp,Annotation anno| 
            m.getFile().toString().matches("%{controller}")
            and m.getName()="{methodname}"
            and anno=m.getAnAnnotation() 
            and anno.getType() = annotp
            and annotp.getName()="{mapping}"
            and sink.getEnclosingCallable()=m
            and sink.asExpr().getParent*() instanceof ReturnStmt
            )
     }
 }
 
 class GetTaintStep extends TaintTracking::AdditionalTaintStep{
     override predicate step(DataFlow::Node src, DataFlow::Node sink){
         exists(MethodAccess ma |
             (ma.getMethod() instanceof GetterMethod or ma.getMethod().getName().matches("get%"))
             and
              src.asExpr() = ma.getQualifier()
             and sink.asExpr() = ma
             )
     }
 }
 
class AsListTaintStep extends TaintTracking::AdditionalTaintStep{
    override predicate step(DataFlow::Node src, DataFlow::Node sink){
        exists(MethodAccess ma |
            (ma.getMethod().getName().matches("asList%"))
            and
             src.asExpr() = ma.getArgument(0)
            and sink.asExpr() = ma
            )
    }
}

 class SetTaintStep extends TaintTracking::AdditionalTaintStep{
     override predicate step(DataFlow::Node src, DataFlow::Node sink){
         exists(MethodAccess ma |
             ( ma.getMethod() instanceof SetterMethod or  ma.getMethod().getName().matches("set%"))
             and
              src.asExpr() = ma.getArgument(0)
             and sink.asExpr() = ma.getQualifier()
             )
     }
 }
 
 class CopyPropertiesTaintStep extends TaintTracking::AdditionalTaintStep {
     override predicate step(DataFlow::Node node1, DataFlow::Node node2) {
         exists(MethodAccess ma |
             ma.getArgument(0)=node1.asExpr() and
             ma.getArgument(1) = node2.asExpr() and
             ma.getMethod().getName()="copyProperties"
         )
     }
 }
 
 class CopyListTaintStep extends TaintTracking::AdditionalTaintStep {
     override predicate step(DataFlow::Node node1, DataFlow::Node node2) {
         exists(MethodAccess ma |
             ma.getArgument(0)=node1.asExpr() and
             ma = node2.asExpr() and
             ma.getMethod().getName()="copyList"
         )
     }
 }
 
 
 
 class MapperTaintStep extends TaintTracking::AdditionalTaintStep{
 
     override predicate step(DataFlow::Node src, DataFlow::Node sink){
         exists(MethodAccess ma |
             (ma.getQualifier().getType().getName().matches("%Dao") or ma.getQualifier().getType().getName().matches("%Mapper"))
             and src.asExpr().getParent*() = ma.getAnArgument()
             and sink.asExpr() = ma
         )
     }
 }

 class EnhancedForTaintStep extends TaintTracking::AdditionalTaintStep{
 
    override predicate step(DataFlow::Node src, DataFlow::Node sink){
        exists(EnhancedForStmt ef |
            src.asExpr()=ef.getExpr()
            and sink.asExpr()=ef.getVariable().getAnAccess()
        )
    }
}
 
 module MyFlow = TaintTracking::Global<ParReturnConfig>;
 int explorationLimit() { result = 100 }
 module MyPartialFlow = MyFlow::FlowExplorationFwd<explorationLimit/0>;
 import MyPartialFlow::PartialPathGraph


 from MyPartialFlow::PartialPathNode  source, MyPartialFlow::PartialPathNode  sink ,MethodAccess m1,int dist
 where MyPartialFlow::partialFlow(source, sink,dist)
 and sink.getNode().asExpr().getParent*()  instanceof MethodAccess
 and sink.getNode().asExpr().getParent*() =m1
 and m1.getQualifier().getType().getName().matches("%Dao")
select m1.getQualifier().getType(),source,sink,m1.getQualifier().getType().toString()+","+m1.getCallee().toString()



