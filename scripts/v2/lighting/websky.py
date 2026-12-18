def dome(key,dusk):
 w=b.data.worlds.new(key);w.use_nodes=True;w.use_fake_user=True
 w.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.44,.64,1) if dusk else (.85,1.05,1.35,1)
 return w
