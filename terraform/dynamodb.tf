resource "aws_dynamodb_table" "books" {
  name         = "${var.project_name}-books"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  tags = {
    Name = "${var.project_name}-books"
  }
}

# 出版版（同じ作品の、出版社・訳者・ISBN が違う版）。1作品に複数の版を持てるよう、作品とは別の表にする。
# work_id-index で「この作品の版を全部」を引く。
resource "aws_dynamodb_table" "editions" {
  name         = "${var.project_name}-editions"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  attribute {
    name = "work_id"
    type = "S"
  }

  global_secondary_index {
    name            = "work_id-index"
    hash_key        = "work_id"
    projection_type = "ALL"
  }

  tags = {
    Name = "${var.project_name}-editions"
  }
}

resource "aws_dynamodb_table" "requests" {
  name         = "${var.project_name}-requests"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  tags = {
    Name = "${var.project_name}-requests"
  }
}
