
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
    exists( VarDecl  vd,CallExpr c,VariableDeclarator v,VariableDeclarator v1 |
      source.getFile().toString()="{path}"
      and source.getAstNode()=v1.getChildExpr(0).(ObjectPattern).getAChild()
      and v.getChild(0)=vd
      and v.getChild(1)=c
      and c.getCalleeName()="useRoute"
      and v1.getChild(1).getFirstToken().getValue()=vd.getFirstToken().getValue()
      and v1.getChild(1).getAToken().getValue()="query"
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
  }
  
}






from CommandLineFileNameConfiguration cfg, DataFlow::PathNode source, DataFlow::PathNode sink
where cfg.hasFlowPath(source, sink)
select sink, source, sink, ""



