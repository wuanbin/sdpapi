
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
    source.getFile().toString()="{path}"
    and source instanceof DataFlow::CallNode
    and source.(DataFlow::CallNode).getCalleeName()="{api}"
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
    sink.asExpr().getAChild().getAToken().toString()="{method}" and
    sink.getFile().toString()="{path}"
  }
  
}






from CommandLineFileNameConfiguration cfg, DataFlow::PathNode source, DataFlow::PathNode sink
where cfg.hasFlowPath(source, sink)
select sink.getNode(), source, sink, sink.toString()



