
from typing import TypedDict
from langgraph.graph import END, StateGraph


class State(TypedDict):
    number: int


def double(state: State) -> dict:
    boardnum = state["number"]
    newnum = boardnum * 2

    print("in double")
    print(newnum)

    return {"number": newnum}


def finish(state: State) -> dict:
    boardnum = state["number"]

    print("in finish")
    print(boardnum)

    return {"number": boardnum}


def decision(state: State) -> str:
    if state["number"] < 100:
        print("decision: double")
        return "double"
    else:
        print("decision: finish")
        return "finish"


builder = StateGraph(State)

builder.add_node("double", double)
builder.add_node("finish", finish)

# Entry point
# builder.set_entry_point("double")

builder.set_conditional_entry_point(
    decision,
    {"double": "double", "finish": "finish"},
)
builder.add_conditional_edges(                                   #builder.add_conditional_edges(
    "double",                                                                               #"SOURCE_NODE",
    decision,                                                                               #ROUTING_FUNCTION,
    {"double": "double", "finish": "finish"},                                               #ROUTING_MAP
)                                                                                           #)      

builder.add_edge("finish", END)

graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke({"number": 5})
