class_name HeroLayer
extends Node3D
## Pone todas las mallas descendientes en las capas de render 1 + 2 («hero», T-027).
## La capa 2 marca personajes, banderas y minas («hero»). FillLight y RimLight ya no existen
## (T-037); la capa se conserva para luces o efectos que quieran filtrar solo a los héroes.
## Los hijos que aparezcan luego (vara en hueso, props) tambien se marcan.

const HERO_LAYERS := 3


func _ready() -> void:
	_apply(self)
	child_entered_tree.connect(_on_child)


func _on_child(n: Node) -> void:
	_apply(n)


static func _apply(n: Node) -> void:
	if n is VisualInstance3D:
		(n as VisualInstance3D).layers = HERO_LAYERS
	for c: Node in n.get_children():
		_apply(c)
