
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
      exists(Parameter p ,Expr e|
        source.getFile().toString()="{path}"
        and (e.toString().indexOf("{param}")>=0
            or e.toString().indexOf("this.{param}")>=0)
        and source.asExpr()=e
      ) 
  }
  override predicate isAdditionalTaintStep(DataFlow::Node pred, DataFlow::Node succ) {
    exists(AssignExpr ae |
      pred.asExpr() = ae.getChild(1) and
      succ.asExpr() = ae.getChild(0).getAChild()
    ) or exists(CallExpr c |
      succ instanceof DataFlow::CallNode and
      succ.(DataFlow::CallNode).getAnArgument().asExpr()=c.getAnArgument() and
      pred.asExpr().getFirstToken().getValue() = c.getAnArgument().getFirstToken().getValue() and
      succ.asExpr() = c and
      pred.getContainer()=succ.getContainer()
    )
  }

  override predicate isSink(DataFlow::Node sink) {
    sink.getFile().toString()="{path}"
    and sink instanceof DataFlow::CallNode
    and sink.(DataFlow::CallNode).getCalleeName()="{method}"
    and (sink.(DataFlow::CallNode).getAnArgument().toString().matches("this.{param}")
        or sink.(DataFlow::CallNode).getAnArgument().toString().matches("{param}"))
  }
  
}






from CommandLineFileNameConfiguration cfg, DataFlow::PathNode source, DataFlow::PathNode sink
where cfg.hasFlowPath(source, sink)
select sink, source, sink, ""



