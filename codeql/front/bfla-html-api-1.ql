
/**
 * @kind path-problem
 * @id 2
 */
import javascript
import DataFlow
import DataFlow::PathGraph



class CommandLineFileNameConfiguration extends TaintTracking::Configuration {
  CommandLineFileNameConfiguration() { this = "CommandLineFileNameConfiguration" }

  override predicate isSource(DataFlow::Node source) {
    exists(Parameter p ,Function f,VariableDeclarator v|
      source.getFile().toString()="{path}"
      and p.getEnclosingFunction()=f
      and v=f.getParent()
      and v.getAChild().toString()="{method}"
      and source.asExpr()=p
    ) or
     exists(Parameter p ,Function f,Property v|
      source.getFile().toString()="{path}"
      and p.getEnclosingFunction()=f
      and v=f.getParent()
      and v.getAChild().toString()="{method}"
      and source.asExpr()=p
    )
  }

  override predicate isAdditionalTaintStep(DataFlow::Node pred, DataFlow::Node succ) {
    exists(AssignExpr a |
      a.getChild(1).(MethodCallExpr).getCalleeName()="map" and
      pred.asExpr() = a.getChild(1).(MethodCallExpr).getReceiver() and
      succ.asExpr() = a.getChild(0)
    ) or exists(Property p|
      p.getParent() instanceof ObjectExpr and
      p.getParent().getParent() instanceof  VariableDeclarator and
      pred.asExpr()=p.getChild(1) and
      succ.asExpr()=p.getParent()
    )
  }
 

  override predicate isSink(DataFlow::Node sink) {
    sink.getFile().toString()="{path}"
    and sink.asExpr().getParent().getAChild().getAToken().getValue().indexOf("{api}")>=0
   
  }
  
}




from CommandLineFileNameConfiguration cfg, DataFlow::PathNode source, DataFlow::PathNode sink
where cfg.hasFlowPath(source, sink)
select sink, source, sink, sink.toString()



