package ran.change

default allow := false

limits := {"a3Offset": [-6, 6], "pMax": [30, 46]}

allow if {
	input.approver != ""
	input.approver != input.requester
	bounds := limits[input.param]
	input.value >= bounds[0]
	input.value <= bounds[1]
}
